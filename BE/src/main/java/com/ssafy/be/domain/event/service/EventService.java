package com.ssafy.be.domain.event.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.ssafy.be.domain.aianalysis.dto.request.AiEventEndRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiMismatchEndRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiMismatchEventRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiTheftEventRequest;
import com.ssafy.be.domain.aianalysis.dto.request.DetectionItemDto;
import com.ssafy.be.domain.aianalysis.exception.InvalidSessionException;
import com.ssafy.be.domain.alarm.service.AlarmService;
import com.ssafy.be.domain.event.dto.request.EventListRequest;
import com.ssafy.be.domain.event.dto.response.EventDetailResponse;
import com.ssafy.be.domain.event.dto.response.EventListResponse;
import com.ssafy.be.domain.event.dto.response.EventStatsResponse;
import com.ssafy.be.domain.event.dto.response.EventSummaryResponse;
import com.ssafy.be.domain.event.dto.response.MismatchResponse;
import com.ssafy.be.domain.event.entity.AiDetectionItem;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.global.common.enums.EventType;
import com.ssafy.be.domain.event.exception.EventNotFoundException;
import com.ssafy.be.domain.event.repository.AiDetectionRepository;
import com.ssafy.be.domain.event.repository.EventRepository;
import com.ssafy.be.domain.kiosk.entity.AnalysisSession;
import com.ssafy.be.domain.kiosk.entity.AnalysisStatus;
import com.ssafy.be.domain.kiosk.repository.AnalysisSessionRepository;
import com.ssafy.be.domain.notification.dto.KioskNotification;
import com.ssafy.be.domain.notification.dto.OwnerNotification;
import com.ssafy.be.domain.notification.service.NotificationService;
import com.ssafy.be.domain.alarm.entity.Alarm;
import com.ssafy.be.domain.alarm.repository.AlarmRepository;
import com.ssafy.be.domain.product.entity.Product;
import com.ssafy.be.domain.product.repository.ProductRepository;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreAccessDeniedException;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.domain.video.repository.VideoRepository;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import com.fasterxml.jackson.core.type.TypeReference;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class EventService {

  private final EventRepository eventRepository;
  private final StoreRepository storeRepository;
  private final ProductRepository productRepository;
  private final AiDetectionRepository aiDetectionRepository;
  private final NotificationService notificationService;
  private final AlarmService alarmService;
  private final AlarmRepository alarmRepository;
  private final AnalysisSessionRepository analysisSessionRepository;
  private final VideoRepository videoRepository;
  private final ObjectMapper objectMapper;
  private final com.ssafy.be.global.common.util.S3UrlUtil s3UrlUtil; // S3 URL 변환 유틸리티


  public EventListResponse getEvents(Long userId, Long storeId, EventListRequest request) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    LocalDate targetDate = request.getSearchDate() != null ? request.getSearchDate() : LocalDate.now();
    LocalDateTime startOfDay = targetDate.atStartOfDay();
    LocalDateTime endOfDay = targetDate.atTime(LocalTime.MAX);

    LocalDateTime lastEventTime = null;
    if (request.getLastEventId() != null) {
      Event lastEvent = eventRepository.findById(request.getLastEventId()).orElse(null);
      if (lastEvent != null) {
        lastEventTime = lastEvent.getStartDateTime();
      }
    }

    // Pageable 생성
    PageRequest pageRequest = PageRequest.of(0, request.getSize());

    // 1. Slice로 데이터 조회
    Slice<Event> eventSlice = eventRepository.findEventsWithFilters(
        storeId,
        request.getType(),
        lastEventTime,
        startOfDay,
        endOfDay,
        pageRequest
    );

    Long nextCursor = null;
    if (eventSlice.hasContent()) {
      nextCursor = eventSlice.getContent()
          .get(eventSlice.getContent().size() - 1)
          .getEventId();
    }

    // 2. DTO 변환 및 Slice 메서드 활용
    List<EventSummaryResponse> eventDtos = eventSlice.getContent().stream()
        .map(e -> EventSummaryResponse.of(e, s3UrlUtil)) // S3 URL 변환
        .collect(Collectors.toList());

    // 3. nextCursor 계산 (마지막 이벤트의 ID)
    nextCursor = eventSlice.hasNext() && !eventSlice.getContent().isEmpty()
        ? eventSlice.getContent().get(eventSlice.getContent().size() - 1).getEventId()
        : null;

    return EventListResponse.of(eventDtos, nextCursor, eventSlice.hasNext());
  }

  public EventStatsResponse getEventStats(Long userId, Long storeId, LocalDate searchDate) {
    // 1. 권한 체크 (본인 점포인지)
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    LocalDate targetDate = (searchDate != null) ? searchDate : LocalDate.now();
    LocalDateTime startOfDay = targetDate.atStartOfDay();
    LocalDateTime endOfDay = targetDate.atTime(LocalTime.MAX);

    // 2. DB에서 카테고리별 Count 조회
    List<Object[]> results = eventRepository.findStatsByStore(storeId, startOfDay, endOfDay);

    // 3. 결과를 Map으로 변환하여 처리하기 쉽게 만듦
    Map<EventType, Long> statsMap = results.stream()
        .collect(Collectors.toMap(
            result -> (EventType) result[0],
            result -> (Long) result[1]
        ));

    // 4. 모든 카테고리에 대해 데이터 생성 (0건인 항목 포함)
    List<EventStatsResponse.CategoryStat> stats = Arrays.stream(EventType.values())
        .map(category -> new EventStatsResponse.CategoryStat(
            category.name(),
            statsMap.getOrDefault(category, 0L) // 없으면 0건
        ))
        .collect(Collectors.toList());

    // 5. 전체 개수 계산 및 반환
    int totalCount = stats.stream().mapToInt(s -> s.getCount().intValue()).sum();

    return EventStatsResponse.builder()
        .totalCount(totalCount)
        .stats(stats)
        .build();
  }

  public EventDetailResponse getEventDetail(Long userId, Long eventId) {
    Event event = eventRepository.findEventWithVideoAndStore(eventId)
        .orElseThrow(EventNotFoundException::new); // 404

    // 본인 점포의 사건인지 권한 확인
    if (!event.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException(); // 403
    }

    return EventDetailResponse.of(event, s3UrlUtil);
  }

  public MismatchResponse getMismatchResults(Long userId, Long eventId) {
    // 1. 사건 존재 확인
    Event event = eventRepository.findEventWithMismatchItems(eventId)
        .orElseThrow(EventNotFoundException::new);

    // 2. 권한 확인
    if (!event.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 3. 데이터 조회 및 매핑 (count != aiCount 로직 포함)
    List<MismatchResponse.MismatchItemResponse> itemDtos = event.getAiDetectionItems().stream()
        .map(item -> MismatchResponse.MismatchItemResponse.builder()
            .name(item.getProductName())
            .count(item.getCount())
            .aiCount(item.getAiCount())
            .barcode(item.getProduct() != null ? item.getProduct().getBarcode() : null)
            .isMismatch(item.getCount() != item.getAiCount())
            .build())
        .collect(Collectors.toList());

    return MismatchResponse.builder()
        .items(itemDtos)
        .build();
  }

  // ==================== AI 콜백 관련 메서드 ====================

  @Transactional
  public Long createTheftEvent(AiTheftEventRequest request) {
    Store store = findStoreBySession(request.getSessionId());
    String aiMessage = generateAiMessage(EventType.THEFT, request.getAiScore());

    // videoId로 Video 엔티티 조회 (nullable)
    Video video = null;
    if (request.getVideoId() != null) {
      video = videoRepository.findById(request.getVideoId()).orElse(null);
    }

    Event event = Event.builder()
        .category(EventType.THEFT)
        .aiScore(request.getAiScore())
        .aiMessage(aiMessage)
        .startDateTime(request.getStartDateTime())
        .store(store)
        .video(video)
        .build();

    eventRepository.save(event);
    log.info("도난 이벤트 생성 완료: eventId={}, storeId={}, videoId={}",
        event.getEventId(), store.getStoreId(), request.getVideoId());

    // 1. Kiosk에 절도 의심 음성 URL 전송 (고객호출 설정 포함)
    KioskNotification kioskNotification = KioskNotification.ofTheft(
        event.getEventId(),
        s3UrlUtil.toUrl(store.getSuspiciousVoiceUrl()),
        store.getSuspiciousMsg(),
        store.isEnableCustomerCall(),
        store.getCallStartTime(),
        store.getCallEndTime()
    );
    notificationService.sendToKiosk(store.getStoreId(), kioskNotification);

    // 2. Alarm 생성 및 Owner에게 즉시 WebSocket 알림 전송 (실시간성 확보)
    Alarm alarm = alarmService.createAlarmOnly(store, event, aiMessage);
    
    // ✅ 즉시 WebSocket 알림 전송 (clipUrl 없이)
    OwnerNotification initialNotification = OwnerNotification.ofVideo(
        alarm.getAlarmId(),
        event.getEventId(),
        event.getCategory().name(),
        aiMessage,
        alarm.getTime(),
        null,  // clipUrl은 아직 없음 (나중에 /theft/end에서 업데이트)
        null
    );
    notificationService.sendToOwner(store.getStoreId(), initialNotification);
    log.info("절도 이벤트 즉시 알림 전송: storeId={}, eventId={} (clipUrl은 추후 업데이트 예정)", 
        store.getStoreId(), event.getEventId());

    return event.getEventId();
  }

  @Transactional
  public String saveMismatchToSession(AiMismatchEventRequest request) {
    // storeSessionId로 Store 조회
    Store store = findStoreBySession(request.getStoreSessionId());

    // ✅ Upsert 패턴: 기존 세션 조회 후 없으면 생성
    AnalysisSession session = analysisSessionRepository
        .findBySessionId(request.getSessionId())
        .orElseGet(() -> {
          // KioskService가 생성 안 했으면 여기서 생성
          log.info("분석 세션 새로 생성: sessionId={}, storeId={}", 
              request.getSessionId(), store.getStoreId());
          AnalysisSession newSession = AnalysisSession.builder()
              .sessionId(request.getSessionId())
              .store(store)
              .status(AnalysisStatus.PENDING)
              .expiresAt(LocalDateTime.now().plusMinutes(10))
              .build();
          return analysisSessionRepository.save(newSession);
        });

    // AI 인식 항목을 JSON으로 변환하여 세션에 저장
    String aiDetectedItemsJson = convertDetectionItemsToJson(request.getItems());
    session.updateAiDetection(request.getVideoId(), aiDetectedItemsJson, request.getStartDateTime());
    
    // ✅ 변경사항 저장 (updateAiDetection 이후)
    analysisSessionRepository.save(session);

    log.info("AI 인식 결과 저장 완료: sessionId={}, storeId={}, videoId={}, itemCount={}",
        session.getSessionId(), store.getStoreId(), request.getVideoId(),
        request.getItems() != null ? request.getItems().size() : 0);

    return session.getSessionId();
  }

  @Transactional
  public Long createMismatchEvent(AnalysisSession session) {
    Store store = session.getStore();
    
    // videoId로 Video 엔티티 조회
    Video video = null;
    if (session.getVideoId() != null) {
      video = videoRepository.findById(session.getVideoId()).orElse(null);
    }

    Event event = Event.builder()
        .category(EventType.MISMATCH)
        .aiScore(100)
        .aiMessage("임시 메시지") // 나중에 업데이트
        .startDateTime(session.getStartDateTime())
        .store(store)
        .video(video)
        .build();

    eventRepository.save(event);

    List<DetectionItemDto> aiItems = parseAiDetectedItemsInService(session.getAiDetectedItems());
    List<DetectionItemDto> customerItems = parseAiDetectedItemsInService(session.getCustomerItems());
    saveDetectionItemsWithCustomer(event, aiItems, customerItems);
    
    // 간결한 aiMessage 생성 (Owner 알림/타임라인용)
    String aiMessage = generateMismatchSummaryMessage(event.getAiDetectionItems());
    event.updateAiMessage(aiMessage);

    // Alarm 레코드만 생성 (WebSocket 전송은 영상 준비 후에)
    alarmService.createAlarmOnly(store, event, aiMessage);

    log.info("MISMATCH 이벤트 생성 완료: eventId={}, storeId={}", event.getEventId(), store.getStoreId());
    return event.getEventId();
  }
  
  /**
   * 미결제 감지 간결한 요약 메시지 생성 (Owner용)
   * 예: "미결제 의심 행위가 감지되었습니다. (새우깡 외 2건)"
   */
  private String generateMismatchSummaryMessage(List<AiDetectionItem> detectionItems) {
    if (detectionItems == null || detectionItems.isEmpty()) {
      return "미결제 의심 행위가 감지되었습니다.";
    }
    
    // 불일치 항목만 필터링
    List<AiDetectionItem> mismatchItems = detectionItems.stream()
        .filter(item -> item.getCount() != item.getAiCount())
        .collect(Collectors.toList());
    
    if (mismatchItems.isEmpty()) {
      return "미결제 의심 행위가 감지되었습니다.";
    }
    
    // 첫 번째 상품명 + 나머지 개수
    String firstName = mismatchItems.get(0).getProductName();
    int additionalCount = mismatchItems.size() - 1;
    
    if (additionalCount == 0) {
      return String.format("미결제 의심 행위가 감지되었습니다. (%s)", firstName);
    } else {
      return String.format("미결제 의심 행위가 감지되었습니다. (%s 외 %d건)", firstName, additionalCount);
    }
  }

  private Store findStoreBySession(String sessionId) {
    return storeRepository.findBySessionId(sessionId)
        .orElseThrow(() -> new InvalidSessionException(sessionId));
  }

  @Transactional
  public void updateTheftEventEnd(AiEventEndRequest request) {
    Event event = eventRepository.findById(request.getEventId())
        .orElseThrow(EventNotFoundException::new);

    event.updateEndInfo(request.getClipUrl(), request.getEndDateTime());

    if (request.getThumbnailUrl() != null) {
      event.updateThumbnail(request.getThumbnailUrl());
    }

    log.info("절도 이벤트 종료 처리 완료: eventId={}, clipUrl={}", event.getEventId(), request.getClipUrl());
    
    // Owner에게 클립 URL 포함된 업데이트 알림 전송 (WS)
    // - createTheftEvent()에서 이미 clipUrl 없이 1차 알림 전송함
    // - 여기서는 clipUrl이 포함된 2차 알림을 전송하여 영상 재생 가능하도록 함
    // Alarm alarm = alarmRepository.findByEvent(event).orElse(null);
    // if (alarm != null) {
    //     OwnerNotification notification = OwnerNotification.ofVideo(
    //         alarm.getAlarmId(),
    //         event.getEventId(),
    //         event.getCategory().name(),
    //         event.getAiMessage(),
    //         alarm.getTime(),
    //         request.getClipUrl(),  // ✅ 클립 URL 포함
    //         null
    //     );
    //     notificationService.sendToOwner(event.getStore().getStoreId(), notification);
    //     log.info("절도 클립 URL 업데이트 알림 전송: storeId={}, eventId={}, clipUrl={}", 
    //         event.getStore().getStoreId(), event.getEventId(), request.getClipUrl());
    // }
  }

  @Transactional
  public void updateMismatchEventEnd(AiMismatchEndRequest request) {
    // 1. SessionId로 Store 찾기
    Store store = findStoreBySession(request.getSessionId());

    // 2. 해당 Store의 가장 최근 MISMATCH 이벤트 조회
    Event event = eventRepository.findTopByStoreAndCategoryOrderByStartDateTimeDesc(store, EventType.MISMATCH)
        .orElseThrow(EventNotFoundException::new);

    // 3. 이벤트 정보 업데이트
    event.updateMismatchEndInfo(
        request.getHallClipUrl(),
        request.getKioskClipUrl(),
        request.getEndDateTime()
    );
    
    if (request.getThumbnailUrl() != null) {
	    event.updateThumbnail(request.getThumbnailUrl());
	  }

    // 4. ✅ AnalysisSession도 업데이트 (clip URLs 저장)
    // Store의 가장 최근 세션 조회
    List<AnalysisStatus> activeStatuses = List.of(
        AnalysisStatus.PENDING, 
        AnalysisStatus.PAYMENT_CHECKED, 
        AnalysisStatus.COMPLETED
    );
    analysisSessionRepository.findTopByStoreAndStatusInOrderByCreatedAtDesc(store, activeStatuses)
        .ifPresent(session -> {
            session.updateClipUrls(
                request.getHallClipUrl(),
                request.getKioskClipUrl(),
                request.getEndDateTime(),
                request.getThumbnailUrl()
            );
            log.info("AnalysisSession 클립 URL 저장 완료: sessionId={}, hallClipUrl={}, kioskClipUrl={}",
                session.getSessionId(), request.getHallClipUrl(), request.getKioskClipUrl());
        });

    log.info("AI 상품 인식 이벤트 종료 처리 완료: eventId={}, sessionId={}, hallClipUrl={}, kioskClipUrl={}",
        event.getEventId(), request.getSessionId(), request.getHallClipUrl(), request.getKioskClipUrl());
        
    // Owner에게 영상 준비 완료 알림 전송 (WS)
    Alarm alarm = alarmRepository.findByEvent(event).orElse(null);
    if (alarm != null) {
        OwnerNotification notification = OwnerNotification.ofVideo(
            alarm.getAlarmId(),
            event.getEventId(),
            event.getCategory().name(),
            event.getAiMessage(),
            alarm.getTime(),
            request.getHallClipUrl(),
            request.getKioskClipUrl()
        );
        notificationService.sendToOwner(event.getStore().getStoreId(), notification);
        log.info("불일치 영상 알림 전송: storeId={}, eventId={}", event.getStore().getStoreId(), event.getEventId());
    }
  }

  private List<DetectionItemDto> parseAiDetectedItemsInService(String json) {
    if (json == null || json.isEmpty()) {
      return Collections.emptyList();
    }
    try {
      List<Map<String, Object>> items = objectMapper.readValue(json, new TypeReference<>() {});
      
      return items.stream()
          .map(item -> {
             String name = (String) item.get("name");
             Integer count = item.get("count") != null ? ((Number) item.get("count")).intValue() : 0;
             return new DetectionItemDto(name, count);
          })
          .collect(Collectors.toList());
    } catch (JsonProcessingException e) {
      log.error("AiDetectedItems JSON 파싱 실패", e);
      return Collections.emptyList();
    }
  }

  public void saveDetectionItems(Event event, List<DetectionItemDto> items) {
    for (DetectionItemDto itemDto : items) {
      Product product = productRepository.findByName(itemDto.getName())
          .orElse(null);

      String productName = itemDto.getName();

      AiDetectionItem detectionItem = AiDetectionItem.builder()
          .productName(productName)
          .count(0)
          .aiCount(itemDto.getCount())
          .product(product)
          .event(event)
          .build();

      aiDetectionRepository.save(detectionItem);
      event.addAiDetectionItem(detectionItem);

      if (product == null) {
        log.warn("상품을 찾을 수 없음: name={}", itemDto.getName());
      }
    }
  }

  public void saveDetectionItemsWithCustomer(Event event, List<DetectionItemDto> aiItems, List<DetectionItemDto> customerItems) {
    // AI 감지 항목과 고객 입력을 매칭하여 저장
    Map<String, Integer> customerMap = customerItems.stream()
        .collect(Collectors.toMap(DetectionItemDto::getName, DetectionItemDto::getCount));

    for (DetectionItemDto aiItem : aiItems) {
      Product product = productRepository.findByName(aiItem.getName())
          .orElse(null);

      String productName = aiItem.getName();
      int aiCount = aiItem.getCount();
      int customerCount = customerMap.getOrDefault(productName, 0); // 고객 입력 수량

      AiDetectionItem detectionItem = AiDetectionItem.builder()
          .productName(productName)
          .count(customerCount)  // 고객이 입력한 수량
          .aiCount(aiCount)      // AI가 감지한 수량
          .product(product)
          .event(event)
          .build();

      aiDetectionRepository.save(detectionItem);
      event.addAiDetectionItem(detectionItem);

      if (product == null) {
        log.warn("상품을 찾을 수 없음: name={}", productName);
      }
    }
  }

  private String generateAiMessage(EventType category, int aiScore) {
    return switch (category) {
      case THEFT -> {
        // aiScore에 따라 메시지 강도 차별화
        if (aiScore >= 85) {
          yield "절도 의심 정황이 명확히 포착되었습니다. 즉각적인 대응을 권장합니다.";
        } else if (aiScore >= 70) {
          yield "절도 의심 행위가 명확히 감지되었습니다. 빠른 확인이 필요합니다.";
        } else {
          yield "절도 의심 행위가 감지되었습니다. 확인 후 조치하시기 바랍니다.";
        }
      }
      case MISMATCH -> String.format("미결제 의심 행위가 감지되었습니다.");
      case LONGTERM -> String.format("장시간 체류 고객이 감지되었습니다.");
      default -> null;
    };
  }

  private String convertDetectionItemsToJson(List<DetectionItemDto> items) {
    if (items == null) {
      return "[]";
    }
    try {
      return objectMapper.writeValueAsString(items);
    } catch (JsonProcessingException e) {
      log.error("DetectionItems JSON 변환 실패", e);
      return "[]";
    }
  }

  // ==================== 오류신고 ====================

  @Transactional
  public void reportError(Long eventId, Boolean errorCheck, String errorComment) {
    Event event = eventRepository.findById(eventId)
        .orElseThrow(EventNotFoundException::new);

    event.updateErrorReport(errorCheck, errorComment);
    log.info("오류신고 완료: eventId={}, errorCheck={}, errorComment={}", eventId, errorCheck, errorComment);
  }

}
