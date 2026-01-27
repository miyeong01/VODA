package com.ssafy.be.domain.aianalysis.dto.request;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.util.List;

@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AiAnalysisStartRequest {
	private String sessionId;      // OpenVidu Session UUID
	private List<String> cameras;  // ["KIOSK", "MAIN_HALL"]
}
