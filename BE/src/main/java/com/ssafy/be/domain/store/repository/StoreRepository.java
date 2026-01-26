package com.ssafy.be.domain.store.repository;

import com.ssafy.be.domain.store.entity.Store;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface StoreRepository extends JpaRepository<Store, Long> {

    // 특정 점주의 점포 목록 조회
    List<Store> findAllByUser_UserId(Long userId);

    // AI 콜백용: sessionUuid로 Store 조회
    Optional<Store> findBySessionUuid(String sessionUuid);
}
