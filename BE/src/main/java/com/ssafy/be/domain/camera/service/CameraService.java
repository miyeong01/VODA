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

  @Transactional
  public Long registerCamera(Long userId, CameraRegisterRequest request) {
    Store store = storeRepository.findById(request.getStoreId())
        .orElseThrow(() -> new StoreNotFoundException());

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    Camera camera = Camera.create(store, request.getRole(), request.getCustomName());
    cameraRepository.save(camera);

    return camera.getCameraId();
  }

  public List<CameraListResponse> getCameras(Long userId, Long storeId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(() -> new StoreNotFoundException());

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    return cameraRepository.findAllByStore_StoreId(storeId).stream()
        .map(CameraListResponse::of)
        .collect(Collectors.toList());
  }

  @Transactional
  public Long updateCameraName(Long userId, Long cameraId, CameraUpdateRequest request) {
    Camera camera = validate(userId, cameraId);
    camera.updateCustomName(request.getCustomName());
    return camera.getCameraId();
  }

  @Transactional
  public Long deleteCamera(Long userId, Long cameraId) {
    Camera camera = validate(userId, cameraId);
    cameraRepository.delete(camera);
    return camera.getCameraId();
  }

  private Camera validate(Long userId, Long cameraId) {
    Camera camera = cameraRepository.findById(cameraId)
        .orElseThrow(() -> new CameraNotFoundException());

    if (!camera.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
    return camera;
  }
}
