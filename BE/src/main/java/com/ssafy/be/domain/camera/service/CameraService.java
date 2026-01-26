package com.ssafy.be.domain.camera.service;

import com.ssafy.be.domain.camera.dto.request.CameraRegisterRequest;
import com.ssafy.be.domain.camera.dto.request.CameraUpdateRequest;
import com.ssafy.be.domain.camera.dto.response.CameraListResponse;
import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.camera.exception.CameraNotFoundException;
import com.ssafy.be.domain.camera.repository.CameraRepository;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreAccessDeniedException;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class CameraService {

  private final CameraRepository cameraRepository;
  private final StoreRepository storeRepository;

  /**
   * 카메라 등록
   */
  @Transactional
  public Long registerCamera(Long userId, CameraRegisterRequest request) {
    // 1. 검증: 점포 존재 및 권한 확인
    Store store = validateStore(userId, request.getStoreId());

    // 2. 처리: 카메라 생성
    Camera camera = Camera.create(store, request.getCameraName(), request.getRole());

    // 3. 저장 및 반환
    cameraRepository.save(camera);
    return camera.getCameraId();
  }

  /**
   * 카메라 목록 조회
   */
  public List<CameraListResponse> getCameras(Long userId, Long storeId) {
    // 1. 검증: 점포 권한 확인
    validateStore(userId, storeId);

    // 2. 처리 및 반환
    return cameraRepository.findAllByStore_StoreId(storeId).stream()
        .map(CameraListResponse::of)
        .collect(Collectors.toList());
  }

  /**
   * 카메라 이름 수정
   */
  @Transactional
  public Long updateCameraName(Long userId, Long cameraId, CameraUpdateRequest request) {
    // 1. 검증: 카메라 존재 및 권한 확인
    Camera camera = validateCamera(userId, cameraId);

    // 2. 처리 및 반환
    camera.updateCameraName(request.getCameraName());
    return camera.getCameraId();
  }

  /**
   * 카메라 삭제
   */
  @Transactional
  public Long deleteCamera(Long userId, Long cameraId) {
    // 1. 검증: 카메라 존재 및 권한 확인
    Camera camera = validateCamera(userId, cameraId);

    // 2. 처리: 삭제 (Soft Delete 적용)
    camera.delete();

    // 3. 반환
    return camera.getCameraId();
  }

  // ================== 공통 검증 로직 ==================

  private Store validateStore(Long userId, Long storeId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
    return store;
  }

  private Camera validateCamera(Long userId, Long cameraId) {
    Camera camera = cameraRepository.findById(cameraId)
        .orElseThrow(CameraNotFoundException::new);

    if (!camera.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
    return camera;
  }
}