package com.ssafy.be.domain.camera.controller;

import com.ssafy.be.domain.camera.dto.request.CameraRegisterRequest;
import com.ssafy.be.domain.camera.dto.request.CameraUpdateRequest;
import com.ssafy.be.domain.camera.dto.response.CameraListResponse;
import com.ssafy.be.domain.camera.service.CameraService;
import com.ssafy.be.global.common.template.ResTemplate;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/cameras")
@RequiredArgsConstructor
public class CameraController {

  private final CameraService cameraService;

  @PostMapping
  public ResTemplate<Map<String, Long>> registerCamera(
      @AuthenticationPrincipal Long userId,
      @Valid @RequestBody CameraRegisterRequest request) {

    Long cameraId = cameraService.registerCamera(userId, request);

    return ResTemplate.success(
        HttpStatus.CREATED,
        "카메라 등록이 완료되었습니다.",
        Map.of("cameraId", cameraId)
    );
  }

  /**
   * 내 점포의 카메라 목록 조회
   */
  @GetMapping("/stores/{storeId}")
  public ResTemplate<List<CameraListResponse>> getCameras(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long storeId) {

    List<CameraListResponse> response = cameraService.getCameras(userId, storeId);

    return ResTemplate.success(
        HttpStatus.OK,
        "카메라 목록 조회가 완료되었습니다.",
        response
    );
  }

  /**
   * 카메라 이름 수정
   */
  @PatchMapping("/{cameraId}")
  public ResTemplate<Map<String, Long>> updateCameraName(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long cameraId,
      @RequestBody CameraUpdateRequest request) {

    Long updatedCameraId = cameraService.updateCameraName(userId, cameraId, request);

    return ResTemplate.success(
        HttpStatus.OK,
        "카메라 이름 수정이 완료되었습니다.",
        Map.of("cameraId", updatedCameraId)
    );
  }

  @DeleteMapping("/{cameraId}")
  public ResTemplate<Map<String, Long>> deleteCamera(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long cameraId) {

    Long deletedCameraId = cameraService.deleteCamera(userId, cameraId);

    return ResTemplate.success(
        HttpStatus.OK,
        "카메라 삭제가 완료되었습니다.",
        Map.of("cameraId", deletedCameraId)
    );
  }
}