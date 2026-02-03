package com.ssafy.be.domain.kiosk.dto.response;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

import java.util.List;

@Getter
@Builder
@AllArgsConstructor
public class AnalysisStartResponse {

  private String analysisSessionId;
  private String storeSessionId; // Store.sessionId (카메라 찾기용)
  private List<DetectedItemDto> detectedItems;
}
