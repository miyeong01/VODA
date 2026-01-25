package com.ssafy.be.domain.camera.dto.response;

import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.global.common.enums.CameraRole;

import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class CameraListResponse {
  private Long cameraId;
  private CameraRole role;
  private String roleDescription;
  private String customName;

  public static CameraListResponse of(Camera camera) {
    return CameraListResponse.builder()
        .cameraId(camera.getCameraId())
        .role(camera.getRole())
        .roleDescription(camera.getRole().getDescription())
        .customName(camera.getCustomName())
        .build();
  }
}
