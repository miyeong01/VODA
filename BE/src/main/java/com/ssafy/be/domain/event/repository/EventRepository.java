package com.ssafy.be.domain.event.repository;

import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.enums.EventType;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;

import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface EventRepository extends JpaRepository<Event, Long> {

  // 1. 사건 목록 조회 (필터링 + 무한 스크롤)
  @Query("SELECT e FROM Event e LEFT JOIN FETCH e.video v " +
      "WHERE e.store.storeId = :storeId " +
      "AND (:category IS NULL OR e.category = :category) " +
      "AND (CAST(:lastEventTime AS timestamp) IS NULL OR e.startDateTime < :lastEventTime) " +
      "AND e.startDateTime BETWEEN :start AND :end " +
      "ORDER BY e.startDateTime DESC")
  Slice<Event> findEventsWithFilters(
      @Param("storeId") Long storeId,
      @Param("category") EventType category,
      @Param("lastEventTime") LocalDateTime lastEventTime,
      @Param("start") LocalDateTime start,
      @Param("end") LocalDateTime end,
      Pageable pageable
  );

  // 2. 사건 유형별 통계 조회
  @Query("SELECT e.category, COUNT(e) FROM Event e " +
      "WHERE e.store.storeId = :storeId " +
      "AND e.startDateTime BETWEEN :start AND :end " +
      "GROUP BY e.category")
  List<Object[]> findStatsByStore(
      @Param("storeId") Long storeId,
      @Param("start") LocalDateTime start,
      @Param("end") LocalDateTime end
  );

  // 3. 사건 상세 조회 : LEFT JOIN으로 수정 (Video가 없어도 사건 정보는 보여줘야 함)
  @Query("SELECT e FROM Event e " +
      "LEFT JOIN FETCH e.video v " +
      "JOIN FETCH e.store s " +
      "WHERE e.eventId = :eventId")
  Optional<Event> findEventWithVideoAndStore(@Param("eventId") Long eventId);

  // 4. 품목 대조 결과 조회
  @Query("SELECT e FROM Event e " +
      "JOIN FETCH e.store s " +
      "LEFT JOIN FETCH e.aiDetectionItems ai " +
      "LEFT JOIN FETCH ai.product p " +
      "WHERE e.eventId = :eventId")
  Optional<Event> findEventWithMismatchItems(@Param("eventId") Long eventId);

  // 5. AI Video 연결용: 해당 시간대에 발생한 Event 중 Video가 연결되지 않은 것들 조회
  @Query("SELECT e FROM Event e " +
      "WHERE e.store.storeId = :storeId " +
      "AND e.startDateTime >= :startTime " +
      "AND e.startDateTime < :endTime " +
      "AND e.video IS NULL")
  List<Event> findUnlinkedEventsByTimeRange(
      @Param("storeId") Long storeId,
      @Param("startTime") LocalDateTime startTime,
      @Param("endTime") LocalDateTime endTime
  );
  // 6. 가장 최근에 생성된 특정 유형의 이벤트 조회 (Mismatch 종료 처리용)
  Optional<Event> findTopByStoreAndCategoryOrderByStartDateTimeDesc(Store store, EventType category);
}
