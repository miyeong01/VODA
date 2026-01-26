package com.ssafy.be.domain.event.service;

import com.ssafy.be.domain.event.dto.request.EventListRequest;
import com.ssafy.be.domain.event.dto.request.EventStatsRequest;
import com.ssafy.be.domain.event.dto.response.EventDetailResponse;
import com.ssafy.be.domain.event.dto.response.EventListResponse;
import com.ssafy.be.domain.event.dto.response.EventStatsResponse;
import com.ssafy.be.domain.event.dto.response.MismatchResponse;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.event.entity.EventCategory;
import com.ssafy.be.domain.event.exception.EventNotFoundException;
import com.ssafy.be.domain.event.repository.EventRepository;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreAccessDeniedException;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class EventService {

  private final EventRepository eventRepository;
  private final StoreRepository storeRepository;

  /**
   * 사건 목록 조회 (무한 스크롤)
   */
  public EventListResponse getEvents(Long userId, Long storeId, EventListRequest request) {
    // 1. 권한 검증: 사용자가 해당 점포의 주인인지 확인
    validateStore(userId, storeId);

    // 2. 파라미터 처리: 검색 시간 범위 및 필터 설정
    LocalDateTime start = getStartDateTime(request.getStartDate());
    LocalDateTime end = getEndDateTime(request.getEndDate());

    // 3. 데이터 조회: 필터 기반 Slice 페이징 조회
    Slice<Event> eventSlice = eventRepository.findEventsWithFilters(
        storeId, request.getType(), start, end, request.getLastEventId(), PageRequest.of(0, request.getSize())
    );

    // 4. 결과 변환 및 반환: Entity -> DTO 매핑
    List<EventDetailResponse> eventDtos = eventSlice.getContent().stream()
        .map(EventDetailResponse::of)
        .collect(Collectors.toList());

    return EventListResponse.builder()
        .hasNext(eventSlice.hasNext())
        .events(eventDtos)
        .build();
  }

  /**
   * 사건 상세 조회
   */
  public EventDetailResponse getEventDetail(Long userId, Long eventId) {
    // 1. 검증: 사건 존재 및 소유권 확인 (직접 서비스 로직에서 처리)
    Event event = validateEvent(userId, eventId);

    // 2. 반환
    return EventDetailResponse.of(event);
  }

  /**
   * 통계 데이터 조회
   */
  public EventStatsResponse getEventStats(Long userId, Long storeId, EventStatsRequest request) {
    // 1. 권한 검증: 점포 소유권 확인
    validateStore(userId, storeId);

    // 2. 파라미터 처리: 통계 집계 기간 설정
    LocalDateTime start = getStartDateTime(request.getStartDate());
    LocalDateTime end = getEndDateTime(request.getEndDate());

    // 3. 데이터 집계: DB에서 카테고리별 카운트 조회
    List<Object[]> results = eventRepository.findStatsByStore(storeId, start, end);
    Map<EventCategory, Long> statsMap = results.stream()
        .collect(Collectors.toMap(result -> (EventCategory) result[0], result -> (Long) result[1]));

    // 4. 결과 가공: 모든 카테고리에 대해 데이터 생성 (0건 포함)
    List<EventStatsResponse.CategoryStat> stats = Arrays.stream(EventCategory.values())
        .map(category -> new EventStatsResponse.CategoryStat(category.name(), statsMap.getOrDefault(category, 0L)))
        .collect(Collectors.toList());

    // 5. 최종 반환
    return EventStatsResponse.builder()
        .totalCount(stats.stream().mapToInt(s -> s.getCount().intValue()).sum())
        .stats(stats)
        .build();
  }

  /**
   * TODO: 사건 영상 클립 URL 업데이트
   */
  @Transactional
  public void updateEventClip(Long userId, Long eventId, String clipUrl) {
  }

  /**
   * TODO: AI 서버로부터 데이터를 받아 사건을 생성하는 로직
   * 여기에 addAiDetectionItem(item) 호출
   */
  @Transactional
  public void createEventFromAi() {}

  /**
   * 사건 상세 및 계산 불일치 결과 조회
   */
  public MismatchResponse getMismatchResults(Long userId, Long eventId) {
    // 1. 권한 검증: 사건 정보 로드
    Event event = validateEvent(userId, eventId);

    // 2. 데이터 매핑: 불일치 품목 리스트 생성
    List<MismatchResponse.MismatchItemResponse> itemDtos = event.getAiDetectionItems().stream()
        .map(item -> MismatchResponse.MismatchItemResponse.builder()
            .name(item.getProduct().getName())
            .count(item.getCount())
            .aiCount(item.getAiCount())
            .barcode(item.getProduct().getBarcode())
            .isMismatch(item.getCount() != item.getAiCount())
            .build())
        .collect(Collectors.toList());

    // 3. 결과 반환
    return MismatchResponse.builder()
        .items(itemDtos)
        .build();
  }

  // ================== 공통 검증 및 유틸리티 로직 ==================

  private void validateStore(Long userId, Long storeId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
  }

  private Event validateEvent(Long userId, Long eventId) {
    Event event = eventRepository.findEventWithVideoAndStore(eventId)
        .orElseThrow(EventNotFoundException::new);
    if (!event.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
    return event;
  }

  private LocalDateTime getStartDateTime(LocalDate startDate) {
    return startDate != null ? startDate.atStartOfDay() : LocalDateTime.of(2000, 1, 1, 0, 0);
  }

  private LocalDateTime getEndDateTime(LocalDate endDate) {
    return endDate != null ? endDate.atTime(23, 59, 59) : LocalDateTime.now();
  }
}