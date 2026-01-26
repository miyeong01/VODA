package com.ssafy.be.domain.camera.repository;

import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.global.common.enums.CameraRole;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface CameraRepository extends JpaRepository<Camera, Long> {

  // 특정 점포의 모든 카메라 조회
  List<Camera> findAllByStore_StoreId(Long storeId);

  // 특정 점포의 카메라 개수 조회
  int countByStore_StoreId(Long storeId);

  // AI 콜백용: sessionUuid와 role로 Camera 조회
  Optional<Camera> findByStore_SessionUuidAndRole(String sessionUuid, CameraRole role);
}
