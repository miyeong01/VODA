package com.ssafy.be.domain.kiosk.dto.ai;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

import java.util.List;

@Getter
@Builder
@AllArgsConstructor
public class AiVideoRecordRequest {

  private String sessionId;
  private List<String> cameraRoles;
  private String action;

  public static AiVideoRecordRequest stop(String sessionId, List<String> cameraRoles) {
    return AiVideoRecordRequest.builder()
        .sessionId(sessionId)
        .cameraRoles(cameraRoles)
        .action("STOP")
        .build();
  }
}
