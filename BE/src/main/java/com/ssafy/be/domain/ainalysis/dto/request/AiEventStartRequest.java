package com.ssafy.be.domain.ainalysis.dto.request;

import java.time.LocalDateTime;

import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class AiEventStartRequest {
	private String sessionId;      // 매장 식별용 UUID
	private String cameraRole;     // "KIOSK" 등
	private String eventCategory;  // "THEFT", "VIOLENCE" 등 (Enum 매핑)
	private Double aiScore;        // 이상 행동 점수
	private LocalDateTime eventTime; // 발생 시각
}