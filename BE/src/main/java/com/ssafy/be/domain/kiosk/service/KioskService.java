package com.ssafy.be.domain.kiosk.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.ssafy.be.domain.ainalysis.service.AiAnalysisService;
import com.ssafy.be.domain.event.entity.AiDetectionItem;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.event.entity.EventCategory;
import com.ssafy.be.domain.event.repository.AiDetectionRepository;
import com.ssafy.be.domain.event.repository.EventRepository;
import com.ssafy.be.domain.kiosk.dto.ai.AiProductAnalysisResponse;
import com.ssafy.be.domain.kiosk.dto.request.CustomerItemDto;
import com.ssafy.be.domain.kiosk.dto.request.PaymentRequest;
import com.ssafy.be.domain.kiosk.dto.response.AnalysisStartResponse;
import com.ssafy.be.domain.kiosk.dto.response.DetectedItemDto;
import com.ssafy.be.domain.kiosk.dto.response.PaymentResponse;
import com.ssafy.be.domain.kiosk.entity.AnalysisSession;
import com.ssafy.be.domain.kiosk.exception.AnalysisSessionExpiredException;
import com.ssafy.be.domain.kiosk.exception.AnalysisSessionNotFoundException;
import com.ssafy.be.domain.kiosk.repository.AnalysisSessionRepository;
import com.ssafy.be.domain.product.entity.Product;
import com.ssafy.be.domain.product.repository.ProductRepository;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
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
  private final ObjectMapper objectMapper;

  /**
   * 상품 분석 시작
   * 1. AI 서버로 사진 촬영 및 상품 인식 요청
   * 2. AI 서버로 영상 녹화 시작 요청
   * 3. 분석 결과를 AnalysisSession에 저장
   */
  @Transactional
  public AnalysisStartResponse startAnalysis(Long storeId) {
    // 1. Store 조회
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    String sessionUuid = store.getSessionUuid();

    // 2. AI 서버에 상품 분석 요청
    AiProductAnalysisResponse aiResponse = aiAnalysisService.analyzeProducts(sessionUuid);

    // 3. AI 서버에 영상 녹화 시작 요청
    aiAnalysisService.startVideoRecording(sessionUuid);

    // 4. 분석 결과를 JSON으로 변환
    String aiDetectedItemsJson = convertToJson(aiResponse.getItems());

    // 5. AnalysisSession 생성 및 저장
    String analysisSessionId = UUID.randomUUID().toString();
    AnalysisSession session = AnalysisSession.create(analysisSessionId, store, aiDetectedItemsJson);
    analysisSessionRepository.save(session);

    log.info("상품 분석 세션 생성: sessionId={}, storeId={}, itemCount={}",
        analysisSessionId, storeId, aiResponse.getItems().size());

    // 6. 응답 생성
    List<DetectedItemDto> detectedItems = aiResponse.getItems().stream()
        .map(item -> new DetectedItemDto(item.getName(), item.getCount()))
        .collect(Collectors.toList());

    return AnalysisStartResponse.builder()
        .analysisSessionId(analysisSessionId)
        .detectedItems(detectedItems)
        .build();
  }

  /**
   * 결제 처리
   * 1. AI 인식 결과와 고객 입력 비교
   * 2. 불일치 시 MISMATCH 이벤트 생성
   * 3. 영상 녹화 종료 및 clipUrl 저장
   */
  @Transactional
  public PaymentResponse processPayment(PaymentRequest request) {
    // 1. AnalysisSession 조회
    AnalysisSession session = analysisSessionRepository.findBySessionId(request.getAnalysisSessionId())
        .orElseThrow(() -> new AnalysisSessionNotFoundException(request.getAnalysisSessionId()));

    // 2. 세션 만료 확인
    if (session.isExpired()) {
      throw new AnalysisSessionExpiredException(request.getAnalysisSessionId());
    }

    Store store = session.getStore();
    String sessionUuid = store.getSessionUuid();

    // 3. AI 인식 결과 파싱
    List<DetectedItemDto> aiItems = parseAiDetectedItems(session.getAiDetectedItems());

    // 4. 고객 입력과 비교하여 불일치 항목 추출
    List<PaymentResponse.MismatchItemDto> mismatchItems = findMismatchItems(aiItems, request.getCustomerItems());

    // 5. 영상 녹화 종료 및 clipUrl 수신
    String clipUrl = aiAnalysisService.stopVideoRecording(sessionUuid);

    Long eventId = null;
    boolean hasMismatch = !mismatchItems.isEmpty();

    // 6. 불일치 존재 시 이벤트 생성
    if (hasMismatch) {
      eventId = createMismatchEvent(store, mismatchItems, clipUrl);
      log.info("MISMATCH 이벤트 생성: eventId={}, mismatchCount={}", eventId, mismatchItems.size());
    }

    // 7. 세션 완료 처리
    session.complete();

    return PaymentResponse.builder()
        .success(true)
        .hasMismatch(hasMismatch)
        .eventId(eventId)
        .mismatchItems(mismatchItems)
        .build();
  }

  /**
   * AI 인식 결과와 고객 입력을 비교하여 불일치 항목 추출
   */
  private List<PaymentResponse.MismatchItemDto> findMismatchItems(
      List<DetectedItemDto> aiItems,
      List<CustomerItemDto> customerItems) {

    // AI 인식 결과를 Map으로 변환 (name -> count)
    Map<String, Integer> aiItemMap = aiItems.stream()
        .collect(Collectors.toMap(
            DetectedItemDto::getName,
            DetectedItemDto::getCount,
            (existing, replacement) -> existing + replacement
        ));

    // 고객 입력을 Map으로 변환 (name -> count)
    Map<String, Integer> customerItemMap = customerItems.stream()
        .collect(Collectors.toMap(
            CustomerItemDto::getName,
            CustomerItemDto::getCount,
            (existing, replacement) -> existing + replacement
        ));

    List<PaymentResponse.MismatchItemDto> mismatchItems = new ArrayList<>();

    // 모든 상품명 수집 (AI + 고객)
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

  /**
   * MISMATCH 이벤트 생성
   */
  private Long createMismatchEvent(Store store, List<PaymentResponse.MismatchItemDto> mismatchItems, String clipUrl) {
    // 1. Event 생성
    Event event = Event.builder()
        .category(EventCategory.MISMATCH)
        .aiScore(calculateMismatchScore(mismatchItems))
        .aiMessage(generateMismatchMessage(mismatchItems))
        .startDateTime(LocalDateTime.now())
        .store(store)
        .build();

    // clipUrl 설정
    if (clipUrl != null) {
      event.updateEndInfo(clipUrl, LocalDateTime.now());
    }

    eventRepository.save(event);

    // 2. AiDetectionItem 저장
    for (PaymentResponse.MismatchItemDto mismatchItem : mismatchItems) {
      // Product 테이블에서 이름으로 조회 (없으면 null)
      Product product = productRepository.findByName(mismatchItem.getName()).orElse(null);

      AiDetectionItem detectionItem = AiDetectionItem.builder()
          .productName(mismatchItem.getName())
          .count(mismatchItem.getCustomerCount())
          .aiCount(mismatchItem.getAiCount())
          .product(product)
          .event(event)
          .build();

      aiDetectionRepository.save(detectionItem);
      event.addAiDetectionItem(detectionItem);
    }

    return event.getEventId();
  }

  private int calculateMismatchScore(List<PaymentResponse.MismatchItemDto> mismatchItems) {
    // 불일치 개수에 따른 점수 계산 (예: 불일치 개수 * 20, 최대 100)
    return Math.min(mismatchItems.size() * 20, 100);
  }

  private String generateMismatchMessage(List<PaymentResponse.MismatchItemDto> mismatchItems) {
    int totalDiff = mismatchItems.stream()
        .mapToInt(item -> Math.abs(item.getAiCount() - item.getCustomerCount()))
        .sum();
    return String.format("결제 상품 수량과 실제 상품 수량이 일치하지 않습니다. (불일치 항목: %d개, 총 차이: %d개)",
        mismatchItems.size(), totalDiff);
  }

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
              (Integer) item.get("count")
          ))
          .collect(Collectors.toList());
    } catch (JsonProcessingException e) {
      log.error("JSON 파싱 실패", e);
      return Collections.emptyList();
    }
  }
}
