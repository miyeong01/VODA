package com.ssafy.be.domain.alarm.repository;

import com.ssafy.be.domain.alarm.entity.Alarm;
import com.ssafy.be.domain.event.entity.Event;
import java.time.LocalDateTime;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface AlarmRepository extends JpaRepository<Alarm, Long> {

  // 1. 알림 목록 조회 (필터링 + 무한 스크롤)
  @Query("SELECT a FROM Alarm a " +
      "WHERE a.store.storeId = :storeId " +
      "AND a.isRead = false " +
      "AND (CAST(:lastAlarmTime AS timestamp) IS NULL OR a.time < :lastAlarmTime) " +
      "ORDER BY a.time DESC")
  Slice<Alarm> findAlarms(
      @Param("storeId") Long storeId,
      @Param("lastAlarmTime") LocalDateTime lastAlarmTime,
      Pageable pageable
  );

  // 2. 안 읽은 알림 개수 카운트 (뱃지 표시용)
  long countByStore_StoreIdAndIsReadFalse(Long storeId);

  // 3. 특정 점포의 모든 알림 읽음 처리
  @Modifying(clearAutomatically = true)
  @Query("UPDATE Alarm a SET a.isRead = true " +
      "WHERE a.store.storeId = :storeId AND a.isRead = false")
  int markAllAsReadByStoreId(@Param("storeId") Long storeId);

  // 4. 이벤트로 알림 조회
  Optional<Alarm> findByEvent(Event event);
}
