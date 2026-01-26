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

  public EventListResponse getEvents(Long userId, Long storeId, EventListRequest request) {
    LocalDateTime start = request.getStartDate() != null ? request.getStartDate().atStartOfDay() : LocalDateTime.of(2000, 1, 1, 0, 0);
    LocalDateTime end = request.getEndDate() != null ? request.getEndDate().atTime(23, 59, 59) : LocalDateTime.now();
    EventCategory category = request.getType();

    // Pageable 생성
    PageRequest pageRequest = PageRequest.of(0, request.getSize());

    // 1. Slice로 데이터 조회
    Slice<Event> eventSlice = eventRepository.findEventsWithFilters(
        storeId, category, start, end, request.getLastEventId(), pageRequest
    );

    // 2. DTO 변환 및 Slice 메서드 활용
    List<EventDetailResponse> eventDtos = eventSlice.getContent().stream()
        .map(EventDetailResponse::of)
        .collect(Collectors.toList());

    return EventListResponse.builder()
        .hasNext(eventSlice.hasNext()) // Slice가 제공하는 hasNext() 사용
        .events(eventDtos)
        .build();
  }

  public EventStatsResponse getEventStats(Long userId, Long storeId, EventStatsRequest request) {
    // 1. 권한 체크 (본인 점포인지)
    Store store = storeRepository.findById(storeId)
        .orElseThrow(() -> new StoreNotFoundException());
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 2. 시간 범위 설정 (기본값: 전체 기간 또는 요청된 기간)
    LocalDateTime start = request.getStartDate() != null ? request.getStartDate().atStartOfDay() : LocalDateTime.of(2000, 1, 1, 0, 0);
    LocalDateTime end = request.getEndDate() != null ? request.getEndDate().atTime(23, 59, 59) : LocalDateTime.now();

    // 3. DB에서 카테고리별 Count 조회
    List<Object[]> results = eventRepository.findStatsByStore(storeId, start, end);

    // 4. 결과를 Map으로 변환하여 처리하기 쉽게 만듦
    Map<EventCategory, Long> statsMap = results.stream()
        .collect(Collectors.toMap(
            result -> (EventCategory) result[0],
            result -> (Long) result[1]
        ));

    // 5. 모든 카테고리에 대해 데이터 생성 (0건인 항목 포함)
    List<EventStatsResponse.CategoryStat> stats = Arrays.stream(EventCategory.values())
        .map(category -> new EventStatsResponse.CategoryStat(
            category.name(),
            statsMap.getOrDefault(category, 0L) // 없으면 0건
        ))
        .collect(Collectors.toList());

    // 6. 전체 개수 계산 및 반환
    int totalCount = stats.stream().mapToInt(s -> s.getCount().intValue()).sum();

    return EventStatsResponse.builder()
        .totalCount(totalCount)
        .stats(stats)
        .build();
  }

  // 1. 사건 상세 조회
  public EventDetailResponse getEventDetail(Long userId, Long eventId) {
    Event event = eventRepository.findEventWithVideoAndStore(eventId)
        .orElseThrow(() -> new EventNotFoundException()); // 404

    // 본인 점포의 사건인지 권한 확인
    if (!event.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException(); // 403
    }

    return EventDetailResponse.of(event);
  }

  public MismatchResponse getMismatchResults(Long userId, Long eventId) {
    // 1. 사건 존재 확인
    Event event = eventRepository.findEventWithVideoAndStore(eventId)
        .orElseThrow(() -> new EventNotFoundException());

    // 2. 권한 확인
    if (!event.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 3. 데이터 조회 및 매핑 (count != aiCount 로직 포함)
    List<MismatchResponse.MismatchItemResponse> itemDtos = event.getAiDetectionItems().stream()
        .map(item -> MismatchResponse.MismatchItemResponse.builder()
            .name(item.getProduct().getName())
            .count(item.getCount())
            .aiCount(item.getAiCount())
            .barcode(item.getProduct().getBarcode())
            .isMismatch(item.getCount() != item.getAiCount())
            .build())
        .collect(Collectors.toList());

    return MismatchResponse.builder()
        .items(itemDtos)
        .build();
  }
}
