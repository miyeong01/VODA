package com.ssafy.be.domain.kiosk.dto.ai;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
@AllArgsConstructor
public class AiVideoRecordRequest {

  private String sessionId;
  private String cameraRole;
  private String action;

  public static AiVideoRecordRequest start(String sessionId, String cameraRole) {
    return AiVideoRecordRequest.builder()
        .sessionId(sessionId)
        .cameraRole(cameraRole)
        .action("START")
        .build();
  }

  public static AiVideoRecordRequest stop(String sessionId, String cameraRole) {
    return AiVideoRecordRequest.builder()
        .sessionId(sessionId)
        .cameraRole(cameraRole)
        .action("STOP")
        .build();
  }
}
