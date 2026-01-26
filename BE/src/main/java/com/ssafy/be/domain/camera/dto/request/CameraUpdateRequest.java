package com.ssafy.be.domain.camera.dto.request;

import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class CameraUpdateRequest {
  @NotBlank(message = "수정할 카메라 이름은 필수입니다.")
  private String cameraName;
}
