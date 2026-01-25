package com.ssafy.be.domain.camera.repository;

import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.product.entity.Product;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface CameraRepository extends JpaRepository<Camera, Long> {

  // 특정 점포의 모든 카메라 조회
  List<Camera> findAllByStore_StoreId(Long storeId);

  // 특정 점포의 카메라 개수 조회
  int countByStore_StoreId(Long storeId);
}
