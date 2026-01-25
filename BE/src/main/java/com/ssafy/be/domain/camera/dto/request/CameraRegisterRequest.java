package com.ssafy.be.domain.camera.dto.request;

import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class CameraRegisterRequest {
  private Long storeId;
  private String cameraName;
  private String url;
}
