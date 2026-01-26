package com.ssafy.be.domain.event.repository;

import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.event.entity.EventCategory;
import com.ssafy.be.domain.store.entity.Store;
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
      "AND (e.createdAt BETWEEN :start AND :end) " +
      "AND (:lastEventId IS NULL OR e.eventId < :lastEventId) " +
      "ORDER BY e.eventId DESC")
  Slice<Event> findEventsWithFilters(
      @Param("storeId") Long storeId,
      @Param("category") EventCategory category,
      @Param("start") LocalDateTime start,
      @Param("end") LocalDateTime end,
      @Param("lastEventId") Long lastEventId,
      Pageable pageable
  );

  // 2. 사건 유형별 통계 조회
  @Query("SELECT e.category, COUNT(e) FROM Event e " +
      "WHERE e.store.storeId = :storeId " +
      "AND e.createdAt BETWEEN :start AND :end " +
      "GROUP BY e.category")
  List<Object[]> findStatsByStore(
      @Param("storeId") Long storeId,
      @Param("start") LocalDateTime start,
      @Param("end") LocalDateTime end
  );

  // 3. 사건 상세 조회 (N+1 방지 Fetch Join)
  @Query("SELECT e FROM Event e " +
      "JOIN FETCH e.video v " +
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
}
