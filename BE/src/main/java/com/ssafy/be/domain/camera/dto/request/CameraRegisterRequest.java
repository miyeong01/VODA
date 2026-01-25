package com.ssafy.be.domain.camera.dto.request;

import com.ssafy.be.global.common.enums.CameraRole;

import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class CameraRegisterRequest {
  private Long storeId;
  private String customName;
  private CameraRole role;
  private String url;
}
