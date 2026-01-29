package com.ssafy.be.domain.kiosk.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.ssafy.be.domain.aianalysis.service.AiAnalysisService;
import com.ssafy.be.domain.alarm.service.AlarmService;
import com.ssafy.be.domain.event.entity.AiDetectionItem;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.global.common.enums.EventType;
import com.ssafy.be.domain.event.repository.AiDetectionRepository;
import com.ssafy.be.domain.event.repository.EventRepository;
import com.ssafy.be.domain.kiosk.dto.ai.AiProductAnalysisResponse;
import com.ssafy.be.domain.kiosk.dto.request.KioskItemDto;
import com.ssafy.be.domain.kiosk.dto.request.PaymentConfirmRequest;
import com.ssafy.be.domain.kiosk.dto.request.PaymentRequest;
import com.ssafy.be.domain.kiosk.dto.response.AnalysisStartResponse;
import com.ssafy.be.domain.kiosk.dto.response.DetectedItemDto;
import com.ssafy.be.domain.kiosk.dto.response.PaymentConfirmResponse;
import com.ssafy.be.domain.kiosk.dto.response.PaymentResponse;
import com.ssafy.be.domain.kiosk.dto.response.ProductSearchItemDto;
import com.ssafy.be.domain.kiosk.dto.response.ProductSearchResponse;
import com.ssafy.be.domain.kiosk.entity.AnalysisSession;
import com.ssafy.be.domain.kiosk.entity.AnalysisStatus;
import com.ssafy.be.domain.kiosk.exception.AnalysisSessionExpiredException;
import com.ssafy.be.domain.kiosk.exception.AnalysisSessionNotFoundException;
import com.ssafy.be.domain.kiosk.repository.AnalysisSessionRepository;
import com.ssafy.be.domain.notification.dto.KioskNotification;
import com.ssafy.be.domain.notification.service.NotificationService;
import com.ssafy.be.domain.product.entity.Product;
import com.ssafy.be.domain.product.repository.ProductRepository;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class KioskService {

  private final StoreRepository storeRepository;
  private final AnalysisSessionRepository analysisSessionRepository;
  private final EventRepository eventRepository;
  private final AiDetectionRepository aiDetectionRepository;
  private final ProductRepository productRepository;
  private final AiAnalysisService aiAnalysisService;
  private final NotificationService notificationService;
  private final AlarmService alarmService;
  private final ObjectMapper objectMapper;

  @PersistenceContext
  private EntityManager entityManager;

  private static final int AI_RESULT_POLL_INTERVAL_MS = 500;
  private static final int AI_RESULT_MAX_WAIT_MS = 30_000;

  /**
   * 상품 분석 시작
   */
  @Transactional
  public AnalysisStartResponse startAnalysis(Long storeId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    String sessionId = store.getSessionId();

    AiProductAnalysisResponse aiResponse = aiAnalysisService.analyzeProducts(sessionId);

    String aiDetectedItemsJson = convertToJson(aiResponse.getItems());

    String analysisSessionId = UUID.randomUUID().toString();
    AnalysisSession session = AnalysisSession.create(analysisSessionId, store, aiDetectedItemsJson);
    analysisSessionRepository.save(session);

    log.info("상품 분석 세션 생성: sessionId={}, storeId={}, itemCount={}",
        analysisSessionId, storeId, aiResponse.getItems().size());

    List<DetectedItemDto> detectedItems = aiResponse.getItems().stream()
        .map(item -> new DetectedItemDto(item.getName(), item.getCount()))
        .collect(Collectors.toList());

    return AnalysisStartResponse.builder()
        .analysisSessionId(analysisSessionId)
        .detectedItems(detectedItems)
        .build();
  }

  /**
   * 상품 검색 (Slice 기반 페이징)
   */
  public ProductSearchResponse searchProducts(String keyword, int page, int size) {
    PageRequest pageRequest = PageRequest.of(page, size);
    Slice<Product> productSlice = productRepository.findByNameContaining(keyword, pageRequest);

    List<ProductSearchItemDto> items = productSlice.getContent().stream()
        .map(product -> new ProductSearchItemDto(product.getBarcode(), product.getName()))
        .collect(Collectors.toList());

    return ProductSearchResponse.builder()
        .items(items)
        .hasNext(productSlice.hasNext())
        .build();
  }

  /**
   * 결제하기
   * 1. 고객 상품 목록을 세션에 저장
   * 2. AI 인식 결과가 아직 없으면 대기 (최대 30초)
   * 3. AI 인식 결과와 고객 입력 비교
   * 4. 불일치 시 WS 알림 전송
   * 5. 비교 결과 반환
   */
  @Transactional
  public PaymentResponse processPayment(PaymentRequest request) {
    // 1. AnalysisSession 조회
    AnalysisSession session = analysisSessionRepository.findBySessionId(request.getAnalysisSessionId())
        .orElseThrow(() -> new AnalysisSessionNotFoundException(request.getAnalysisSessionId()));

    if (session.isExpired()) {
      throw new AnalysisSessionExpiredException(request.getAnalysisSessionId());
    }

    // 2. 고객 상품 목록을 세션에 저장
    String customerItemsJson = convertKioskItemsToJson(request.getCustomerItems());
    session.updateCustomerItems(customerItemsJson);
    analysisSessionRepository.saveAndFlush(session);

    log.info("고객 상품 저장 완료: sessionId={}, itemCount={}",
        request.getAnalysisSessionId(), request.getCustomerItems().size());

    // 3. AI 인식 결과가 아직 없으면 대기
    if (!hasAiResults(session)) {
      log.info("AI 인식 결과 대기 시작: sessionId={}", request.getAnalysisSessionId());
      session = waitForAiResults(request.getAnalysisSessionId());
    }

    // 4. 비교
    List<DetectedItemDto> aiItems = parseAiDetectedItems(session.getAiDetectedItems());
    List<CustomerItemForComparison> customerItems = parseCustomerItems(session.getCustomerItems());
    List<PaymentResponse.MismatchItemDto> mismatchItems = findMismatchItems(aiItems, customerItems);

    boolean hasMismatch = !mismatchItems.isEmpty();

    // 5. 결과를 세션에 저장
    String mismatchResultJson = convertMismatchItemsToJson(mismatchItems);
    session.savePaymentInfo(session.getCustomerItems(), mismatchResultJson);

    // 6. 불일치 시 WS 알림 전송
    if (hasMismatch) {
      sendMismatchNotification(session, mismatchItems);
    }

    log.info("결제하기 완료: sessionId={}, hasMismatch={}, mismatchCount={}",
        request.getAnalysisSessionId(), hasMismatch, mismatchItems.size());

    return PaymentResponse.builder()
        .success(true)
        .hasMismatch(hasMismatch)
        .eventId(null)
        .mismatchItems(mismatchItems)
        .build();
  }

  /**
   * 결제확인 - Event, AiDetectionItem 테이블 저장 + 알림 전송
   */
  @Transactional
  public PaymentConfirmResponse confirmPayment(PaymentConfirmRequest request) {
    AnalysisSession session = analysisSessionRepository.findBySessionId(request.getAnalysisSessionId())
        .orElseThrow(() -> new AnalysisSessionNotFoundException(request.getAnalysisSessionId()));

    if (session.getStatus() != AnalysisStatus.PAYMENT_CHECKED) {
      throw new IllegalStateException("결제하기를 먼저 진행해주세요.");
    }

    Store store = session.getStore();
    String sessionId = store.getSessionId();

    List<PaymentResponse.MismatchItemDto> mismatchItems = parseMismatchResult(session.getMismatchResult());

    Long eventId = null;
    boolean hasMismatch = !mismatchItems.isEmpty();
    String message;

    if (hasMismatch) {
      eventId = createMismatchEventWithNotification(store, session, mismatchItems);
      message = "상품 불일치가 감지되어 이벤트가 생성되었습니다.";
      log.info("MISMATCH 이벤트 생성: eventId={}, mismatchCount={}", eventId, mismatchItems.size());
    } else {
      message = "결제가 정상적으로 완료되었습니다.";
    }

    aiAnalysisService.stopVideoRecording(sessionId);
    session.complete();

    return PaymentConfirmResponse.builder()
        .success(true)
        .eventId(eventId)
        .message(message)
        .build();
  }

  // ==================== AI 결과 대기 ====================

  private boolean hasAiResults(AnalysisSession session) {
    String ai = session.getAiDetectedItems();
    return ai != null && !ai.isEmpty() && !ai.equals("[]");
  }

  /**
   * AI 인식 결과가 세션에 저장될 때까지 폴링 (최대 30초)
   * JPA 1차 캐시를 clear하여 다른 트랜잭션(AI 콜백)의 커밋을 읽을 수 있게 함
   */
  private AnalysisSession waitForAiResults(String sessionId) {
    int maxAttempts = AI_RESULT_MAX_WAIT_MS / AI_RESULT_POLL_INTERVAL_MS;

    for (int i = 0; i < maxAttempts; i++) {
      try {
        Thread.sleep(AI_RESULT_POLL_INTERVAL_MS);
      } catch (InterruptedException e) {
        Thread.currentThread().interrupt();
        throw new IllegalStateException("AI 인식 결과 대기 중 인터럽트 발생");
      }

      entityManager.clear();
      AnalysisSession session = analysisSessionRepository.findBySessionId(sessionId)
          .orElseThrow(() -> new AnalysisSessionNotFoundException(sessionId));

      if (hasAiResults(session)) {
        log.info("AI 인식 결과 수신 완료: sessionId={}, 대기시간={}ms",
            sessionId, (i + 1) * AI_RESULT_POLL_INTERVAL_MS);
        return session;
      }
    }

    throw new IllegalStateException("AI 인식 결과 대기 시간이 초과되었습니다. (최대 " + AI_RESULT_MAX_WAIT_MS / 1000 + "초)");
  }

  // ==================== 불일치 비교 ====================

  private List<PaymentResponse.MismatchItemDto> findMismatchItems(
      List<DetectedItemDto> aiItems,
      List<CustomerItemForComparison> customerItems) {

    Map<String, Integer> aiItemMap = aiItems.stream()
        .collect(Collectors.toMap(
            DetectedItemDto::getName,
            DetectedItemDto::getCount,
            Integer::sum
        ));

    Map<String, Integer> customerItemMap = customerItems.stream()
        .collect(Collectors.toMap(
            CustomerItemForComparison::getName,
            CustomerItemForComparison::getCount,
            Integer::sum
        ));

    List<PaymentResponse.MismatchItemDto> mismatchItems = new ArrayList<>();

    Set<String> allProductNames = new HashSet<>();
    allProductNames.addAll(aiItemMap.keySet());
    allProductNames.addAll(customerItemMap.keySet());

    for (String productName : allProductNames) {
      int aiCount = aiItemMap.getOrDefault(productName, 0);
      int customerCount = customerItemMap.getOrDefault(productName, 0);

      if (aiCount != customerCount) {
        mismatchItems.add(PaymentResponse.MismatchItemDto.builder()
            .name(productName)
            .aiCount(aiCount)
            .customerCount(customerCount)
            .build());
      }
    }

    return mismatchItems;
  }

  // ==================== WS 알림 ====================

  private void sendMismatchNotification(AnalysisSession session, List<PaymentResponse.MismatchItemDto> mismatchItems) {
    List<String> mismatchNames = mismatchItems.stream()
        .map(PaymentResponse.MismatchItemDto::getName)
        .collect(Collectors.toList());

    String aiMessage;
    if (mismatchNames.size() == 1) {
      aiMessage = String.format("AI 분석 결과, 결제 내역과 [%s]의 수량 불일치가 감지되었습니다.", mismatchNames.get(0));
    } else {
      aiMessage = String.format("AI 분석 결과, 결제 내역과 [%s]의 수량 불일치가 감지되었습니다.",
          String.join(", ", mismatchNames));
    }

    Store store = session.getStore();
    KioskNotification kioskNotification = KioskNotification.ofMismatch(null, aiMessage);
    notificationService.sendToKiosk(store.getStoreId(), kioskNotification);

    log.info("불일치 감지 → WS 알림 전송: storeId={}, mismatchCount={}", store.getStoreId(), mismatchNames.size());
  }

  // ==================== Event 생성 ====================

  private Long createMismatchEventWithNotification(Store store, AnalysisSession session,
      List<PaymentResponse.MismatchItemDto> mismatchItems) {

    List<String> mismatchNames = mismatchItems.stream()
        .map(PaymentResponse.MismatchItemDto::getName)
        .collect(Collectors.toList());

    String aiMessage;
    if (mismatchNames.size() == 1) {
      aiMessage = String.format("AI 분석 결과, 결제 내역과 [%s]의 수량 불일치가 감지되었습니다.", mismatchNames.get(0));
    } else {
      aiMessage = String.format("AI 분석 결과, 결제 내역과 [%s]의 수량 불일치가 감지되었습니다.",
          String.join(", ", mismatchNames));
    }

    Event event = Event.builder()
        .category(EventType.MISMATCH)
        .aiScore(null)
        .aiMessage(aiMessage)
        .startDateTime(LocalDateTime.now())
        .thumbnailUrl(session.getThumbnailUrl())
        .store(store)
        .build();

    eventRepository.save(event);

    // AiDetectionItem 저장: AI(aiCount) + 고객(count) merge
    List<DetectedItemDto> aiItems = parseAiDetectedItems(session.getAiDetectedItems());
    List<CustomerItemForComparison> customerItems = parseCustomerItems(session.getCustomerItems());

    Map<String, Integer> aiCountMap = aiItems.stream()
        .collect(Collectors.toMap(DetectedItemDto::getName, DetectedItemDto::getCount, Integer::sum));
    Map<String, Integer> customerCountMap = customerItems.stream()
        .collect(Collectors.toMap(CustomerItemForComparison::getName, CustomerItemForComparison::getCount, Integer::sum));

    Set<String> allNames = new HashSet<>();
    allNames.addAll(aiCountMap.keySet());
    allNames.addAll(customerCountMap.keySet());

    for (String name : allNames) {
      int aiCount = aiCountMap.getOrDefault(name, 0);
      int customerCount = customerCountMap.getOrDefault(name, 0);

      Product product = productRepository.findByName(name).orElse(null);

      AiDetectionItem detectionItem = AiDetectionItem.builder()
          .productName(name)
          .count(customerCount)
          .aiCount(aiCount)
          .product(product)
          .event(event)
          .build();

      aiDetectionRepository.save(detectionItem);
      event.addAiDetectionItem(detectionItem);
    }

    KioskNotification kioskNotification = KioskNotification.ofMismatch(event.getEventId(), aiMessage);
    notificationService.sendToKiosk(store.getStoreId(), kioskNotification);

    alarmService.createAlarm(store, event, aiMessage);

    return event.getEventId();
  }

  // ==================== JSON 변환 헬퍼 ====================

  private String convertToJson(List<AiProductAnalysisResponse.DetectedProduct> items) {
    try {
      return objectMapper.writeValueAsString(items);
    } catch (JsonProcessingException e) {
      log.error("JSON 변환 실패", e);
      return "[]";
    }
  }

  private List<DetectedItemDto> parseAiDetectedItems(String json) {
    try {
      List<Map<String, Object>> items = objectMapper.readValue(json, new TypeReference<>() {});
      return items.stream()
          .map(item -> new DetectedItemDto(
              (String) item.get("name"),
              item.get("count") != null ? ((Number) item.get("count")).intValue() :
                  (item.get("aiCount") != null ? ((Number) item.get("aiCount")).intValue() : 0)
          ))
          .collect(Collectors.toList());
    } catch (JsonProcessingException e) {
      log.error("AI Items JSON 파싱 실패", e);
      return Collections.emptyList();
    }
  }

  private List<CustomerItemForComparison> parseCustomerItems(String json) {
    try {
      List<Map<String, Object>> items = objectMapper.readValue(json, new TypeReference<>() {});
      return items.stream()
          .map(item -> new CustomerItemForComparison(
              (String) item.get("name"),
              item.get("count") != null ? ((Number) item.get("count")).intValue() : 0
          ))
          .collect(Collectors.toList());
    } catch (JsonProcessingException e) {
      log.error("CustomerItems JSON 파싱 실패", e);
      return Collections.emptyList();
    }
  }

  private String convertKioskItemsToJson(List<KioskItemDto> items) {
    try {
      return objectMapper.writeValueAsString(items);
    } catch (JsonProcessingException e) {
      log.error("KioskItems JSON 변환 실패", e);
      return "[]";
    }
  }

  private String convertMismatchItemsToJson(List<PaymentResponse.MismatchItemDto> items) {
    try {
      return objectMapper.writeValueAsString(items);
    } catch (JsonProcessingException e) {
      log.error("MismatchItems JSON 변환 실패", e);
      return "[]";
    }
  }

  private List<PaymentResponse.MismatchItemDto> parseMismatchResult(String json) {
    if (json == null || json.isEmpty()) {
      return Collections.emptyList();
    }
    try {
      List<Map<String, Object>> items = objectMapper.readValue(json, new TypeReference<>() {});
      return items.stream()
          .map(item -> PaymentResponse.MismatchItemDto.builder()
              .name((String) item.get("name"))
              .aiCount((Integer) item.get("aiCount"))
              .customerCount((Integer) item.get("customerCount"))
              .build())
          .collect(Collectors.toList());
    } catch (JsonProcessingException e) {
      log.error("MismatchResult JSON 파싱 실패", e);
      return Collections.emptyList();
    }
  }

  private record CustomerItemForComparison(String name, int count) {
    public String getName() { return name; }
    public int getCount() { return count; }
  }
}
