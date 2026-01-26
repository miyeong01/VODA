package com.ssafy.be.domain.kiosk.dto.ai;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
@AllArgsConstructor
public class AiProductAnalysisRequest {

  private String sessionId;
  private String cameraRole;
}
