package com.ssafy.be.domain.camera.dto.response;

import com.ssafy.be.domain.camera.entity.Camera;
<<<<<<< HEAD
import com.ssafy.be.global.common.enums.CameraRole;

=======
import com.ssafy.be.domain.camera.entity.CameraRole;
>>>>>>> origin/develop
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class CameraListResponse {
  private Long cameraId;
<<<<<<< HEAD
  private CameraRole role;
=======
  private String role;
>>>>>>> origin/develop
  private String roleDescription;
  private String customName;

  public static CameraListResponse of(Camera camera) {
    return CameraListResponse.builder()
        .cameraId(camera.getCameraId())
<<<<<<< HEAD
        .role(camera.getRole())
        .roleDescription(camera.getRole().getDescription())
        .customName(camera.getCustomName())
=======
        .role(camera.getRole().name())
        .roleDescription(camera.getRole().getDescription())
        .customName(camera.getCameraName())
>>>>>>> origin/develop
        .build();
  }
}
