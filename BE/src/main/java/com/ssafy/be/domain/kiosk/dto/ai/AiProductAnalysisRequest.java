package com.ssafy.be.domain.kiosk.dto.ai;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

import java.util.List;

@Getter
@Builder
@AllArgsConstructor
public class AiProductAnalysisRequest {

  private String sessionId;
  private String storeSessionId; // Store.sessionId (카메라 찾기용)
  private List<String> cameraRoles;
}
