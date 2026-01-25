package com.ssafy.be.domain.camera.dto.request;

<<<<<<< HEAD
import com.ssafy.be.global.common.enums.CameraRole;

=======
import com.ssafy.be.domain.camera.entity.CameraRole;
>>>>>>> origin/develop
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class CameraRegisterRequest {
  private Long storeId;
  private String customName;
  private CameraRole role;
  private String url;
  private CameraRole role;
}
