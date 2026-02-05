package com.ssafy.be.domain.kiosk.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.ssafy.be.domain.aianalysis.service.AiAnalysisService;
import com.ssafy.be.domain.kiosk.dto.request.KioskItemDto;
import com.ssafy.be.domain.kiosk.dto.request.PaymentConfirmRequest;
import com.ssafy.be.domain.kiosk.dto.request.PaymentRequest;
import com.ssafy.be.domain.kiosk.dto.response.AnalysisStartResponse;
import com.ssafy.be.domain.event.service.EventService;
import com.ssafy.be.domain.kiosk.dto.response.DetectedItemDto;
import com.ssafy.be.domain.kiosk.dto.response.PaymentConfirmResponse;
import com.ssafy.be.domain.kiosk.dto.response.PaymentResponse;
import com.ssafy.be.domain.kiosk.dto.response.ProductSearchItemDto;
import com.ssafy.be.domain.kiosk.dto.response.ProductSearchResponse;
import com.ssafy.be.domain.kiosk.dto.ai.AiProductAnalysisResponse;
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
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class KioskService {

  private final StoreRepository storeRepository;
  private final AnalysisSessionRepository analysisSessionRepository;
  private final ProductRepository productRepository;
  private final AiAnalysisService aiAnalysisService;
  private final NotificationService notificationService;
  private final EventService eventService; // Add EventService dependency explicitly if not already used in constructor.
  private final ObjectMapper objectMapper;

  @PersistenceContext
  private EntityManager entityManager;

  private static final int AI_RESULT_POLL_INTERVAL_MS = 500;
  private static final int AI_RESULT_MAX_WAIT_MS = 30_000;

  /**
   * 상품 분석 시작
   * - AI로 상품 사진 촬영 및 분석 시작 요청만 보냄
   * - AnalysisSession은 AI 콜백(/ai/events/mismatch)에서 EventService가 생성
   */
  @Transactional
  public AnalysisStartResponse startAnalysis(Long storeId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    // 매번 새로운 sessionId 생성
    String sessionId = UUID.randomUUID().toString();
    log.info("분석 세션 ID 생성: sessionId={}, storeId={}", sessionId, storeId);

    // [New] 세션 선행 생성 및 저장 (Race Condition 방지)
    AnalysisSession session = AnalysisSession.create(sessionId, store);
    analysisSessionRepository.save(session);
    log.info("분석 세션 선행 생성 완료: sessionId={}", sessionId);

    // AI 분석 시작 요청 (AnalysisSession은 AI 콜백에서 EventService가 생성)
    AiProductAnalysisResponse aiResponse = aiAnalysisService.analyzeProducts(sessionId, store.getSessionId());

    log.info("AI 상품 분석 시작 완료: storeId={}, sessionId={}", storeId, sessionId);
    
    // DetectedProduct → DetectedItemDto 변환
    List<DetectedItemDto> detectedItems = aiResponse.getItems().stream()
        .map(item -> new DetectedItemDto(item.getName(), item.getCount()))
        .collect(Collectors.toList());
    
    // 프론트엔드에 분석 세션 ID 및 AI 인식 결과 반환
    return AnalysisStartResponse.builder()
        .analysisSessionId(sessionId)
        .storeSessionId(store.getSessionId())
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
  public PaymentResponse processPayment(String analysisSessionId, PaymentRequest request) {
    // 1. AnalysisSession 조회
    AnalysisSession session = analysisSessionRepository.findBySessionId(analysisSessionId)
        .orElseThrow(() -> new AnalysisSessionNotFoundException(analysisSessionId));

    if (session.isExpired()) {
      throw new AnalysisSessionExpiredException(analysisSessionId);
    }

    // 2. 고객 상품 목록을 세션에 저장
    String customerItemsJson = convertKioskItemsToJson(request.getCustomerItems());
    session.updateCustomerItems(customerItemsJson);
    analysisSessionRepository.saveAndFlush(session);

    log.info("고객 상품 저장 완료: sessionId={}, itemCount={}",
        analysisSessionId, request.getCustomerItems().size());

    // 3. AI 인식 결과가 아직 없으면 대기
    if (!hasAiResults(session)) {
      log.info("AI 인식 결과 대기 시작: sessionId={}", analysisSessionId);
      session = waitForAiResults(analysisSessionId);
    }

    // 4. 비교
    List<DetectedItemDto> aiItems = parseAiDetectedItems(session.getAiDetectedItems());
    List<CustomerItemForComparison> customerItems = parseCustomerItems(session.getCustomerItems());
    
    // 🔍 비교 로그 추가
    log.info("=== 📊 상품 비교 시작 ===");
    log.info("🤖 [AI 감지] 총 {}종", aiItems.size());
    aiItems.forEach(item -> log.info("   - {}: {}개", item.getName(), item.getCount()));
    log.info("🛒 [고객 입력] 총 {}종", customerItems.size());
    customerItems.forEach(item -> log.info("   - {}: {}개", item.getName(), item.getCount()));
    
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
        analysisSessionId, hasMismatch, mismatchItems.size());

    return PaymentResponse.builder()
        .success(true)
        .hasMismatch(hasMismatch)
        .mismatchItems(mismatchItems)
        .build();
  }

  /**
   * 결제 종료 처리
   * - AI 서버로 영상 녹화 종료 요청 전송
   * - 불일치 시 Event 생성 및 Owner 알림
   */
  @Transactional
  public void completePayment(String sessionId, boolean hasMismatch) {
     // 1. 세션 조회
     AnalysisSession session = analysisSessionRepository.findBySessionId(sessionId)
         .orElseThrow(() -> new AnalysisSessionNotFoundException(sessionId));
     
     // 2. 불일치 시 Event 생성
     Long eventId = null;
     if (hasMismatch) {
         eventId = eventService.createMismatchEvent(session);
         log.info("결제 불일치 → Event 생성 완료: eventId={}", eventId);
     }
     
     // 3. 세션 완료 처리
     session.complete();

     // 4. AI 서버로 녹화 종료 요청
     aiAnalysisService.stopVideoRecording(sessionId, session.getStore().getSessionId(), hasMismatch);
  }

  // ==================== AI 결과 대기 ====================

  private boolean hasAiResults(AnalysisSession session) {
    String ai = session.getAiDetectedItems();
    // 빈 배열 []도 유효한 AI 결과 (상품 없음)
    return ai != null && !ai.isEmpty();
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
    // 고객이 더 담은 경우 vs 빼먹은 경우 분류
    List<String> addedItems = new ArrayList<>();  // 고객 > AI
    List<String> missedItems = new ArrayList<>();  // 고객 < AI
    
    for (PaymentResponse.MismatchItemDto item : mismatchItems) {
      int diff = Math.abs(item.getCustomerCount() - item.getAiCount());
      String itemDesc = String.format("%s %d개", item.getName(), diff);  // 괄호 제거
      
      if (item.getCustomerCount() > item.getAiCount()) {
        // 고객이 더 많이 담음
        addedItems.add(itemDesc);
      } else {
        // 고객이 빼뜨림
        missedItems.add(itemDesc);
      }
    }
    
    // 메시지 생성
    List<String> messages = new ArrayList<>();
    
    if (!missedItems.isEmpty()) {
      String missedMsg = String.format("%s를 빼먹지 않으셨나요?", String.join(", ", missedItems));
      messages.add(missedMsg);
    }
    
    if (!addedItems.isEmpty()) {
      String addedMsg = String.format("%s를 더 추가하지 않으셨나요?", String.join(", ", addedItems));
      messages.add(addedMsg);
    }
    
    String aiMessage = String.join("\n", messages);  // 줄바꿨 추가

    Store store = session.getStore();
    KioskNotification kioskNotification = KioskNotification.ofMismatch(null, aiMessage);
    notificationService.sendToKiosk(store.getStoreId(), kioskNotification);

    log.info("불일치 감지 → WS 알림 전송: storeId={}, missed={}, added={}", 
        store.getStoreId(), missedItems.size(), addedItems.size());
  }

  // ==================== JSON 변환 헬퍼 ====================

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

  /**
   * 결제 취소 처리 (뒤로가기 시 AI 절도 탐지 재개)
   */
  public void cancelPayment(String analysisSessionId) {
    // 1. 세션 조회
    AnalysisSession session = analysisSessionRepository.findBySessionId(analysisSessionId)
        .orElseThrow(() -> new AnalysisSessionNotFoundException(analysisSessionId));

    // 2. AI 서버로 결제 취소 알림 (AI 절도 탐지 재개)
    aiAnalysisService.cancelPayment(session.getStore().getSessionId());

    log.info("결제 취소 완료: analysisSessionId={}, storeSessionId={}", 
        analysisSessionId, session.getStore().getSessionId());
  }
}
