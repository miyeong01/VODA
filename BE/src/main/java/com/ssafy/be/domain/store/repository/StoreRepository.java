package com.ssafy.be.domain.store.repository;

import com.ssafy.be.domain.store.entity.Store;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface StoreRepository extends JpaRepository<Store, Long> {

    // 특정 점주의 점포 목록 조회
    List<Store> findAllByUser_UserId(Long userId);
}
