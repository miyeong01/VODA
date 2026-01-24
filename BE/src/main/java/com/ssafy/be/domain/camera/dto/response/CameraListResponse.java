package com.ssafy.be.domain.camera.dto.response;

import com.ssafy.be.domain.camera.entity.Camera;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class CameraListResponse {
  private Long cameraId;
  private String cameraName;

  public static CameraListResponse of(Camera camera) {
    return CameraListResponse.builder()
        .cameraId(camera.getCameraId())
        .cameraName(camera.getCameraName())
        .build();
  }
}
