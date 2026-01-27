package com.ssafy.be.domain.store.repository;

import com.ssafy.be.domain.store.entity.Store;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface StoreRepository extends JpaRepository<Store, Long> {

  // 특정 점주의 점포 목록 조회
  List<Store> findAllByUser_UserId(Long userId);

  // AI 콜백용: sessionId로 Store 조회
  Optional<Store> findBySessionId(String sessionId);

  @Modifying(clearAutomatically = true)
  @Query("UPDATE Store s SET s.greetingVoiceUrl = :url WHERE s.storeId = :storeId")
  void updateGreetingUrl(@Param("storeId") Long storeId, @Param("url") String url);

  @Modifying(clearAutomatically = true)
  @Query("UPDATE Store s SET s.suspiciousVoiceUrl = :url WHERE s.storeId = :storeId")
  void updateSuspiciousUrl(@Param("storeId") Long storeId, @Param("url") String url);

  @Modifying(clearAutomatically = true)
  @Query("UPDATE Store s SET s.longTermStayVoiceUrl = :url WHERE s.storeId = :storeId")
  void updateLongTermUrl(@Param("storeId") Long storeId, @Param("url") String url);
}
