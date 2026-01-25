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
    // 1. 점포 조회
    Store store = storeRepository.findById(request.getStoreId())
        .orElseThrow(() -> new StoreNotFoundException());

    // 2. 내 가게인지 검증
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 3. 카메라 생성 및 저장 (url 포함)
<<<<<<< HEAD
    Camera camera = Camera.create(store, request.getRole(), request.getCustomName());
=======
    Camera camera = Camera.of(store, request.getCameraName(), request.getUrl(), request.getRole());
>>>>>>> origin/develop
    cameraRepository.save(camera);

    return camera.getCameraId();
  }

  /**
   * 카메라 목록 조회
   */
  public List<CameraListResponse> getCameras(Long userId, Long storeId) {
    // 1. 점포 조회
    Store store = storeRepository.findById(storeId)
        .orElseThrow(() -> new StoreNotFoundException());

    // 2. 내 가게인지 검증
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 3. 목록 조회 (Entity -> DTO 변환)
    // role 순서 등으로 정렬해서 주면 프론트가 편합니다 (예: KIOSK 먼저)
    return cameraRepository.findAllByStore_StoreId(storeId).stream()
        .map(CameraListResponse::of)
        .collect(Collectors.toList());
  }

  /**
   * 카메라 이름 수정
   */
  @Transactional
  public Long updateCameraName(Long userId, Long cameraId, CameraUpdateRequest request) {
    // 1. 카메라 조회 및 권한 검증
    Camera camera = validate(userId, cameraId);

    // 2. 이름 수정
    camera.updateCustomName(request.getCustomName());

    return camera.getCameraId();
  }

  /**
   * 4. 카메라 삭제
   */
  @Transactional
  public Long deleteCamera(Long userId, Long cameraId) {
    // 1. 카메라 조회 및 권한 검증
    Camera camera = validate(userId, cameraId);

    // 2. 삭제 (실제로는 is_deleted = true 로 업데이트됨)
    cameraRepository.delete(camera);

    return camera.getCameraId();
  }

  // 공통 검증 로직
  private Camera validate(Long userId, Long cameraId) {
    Camera camera = cameraRepository.findById(cameraId)
        .orElseThrow(() -> new CameraNotFoundException());

    if (!camera.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
    return camera;
  }
}