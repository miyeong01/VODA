package com.ssafy.be.domain.ainalysis.dto.request;

import java.time.LocalDateTime;

import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class AiEventEndRequest {
	private Long eventId;          // Start 응답으로 받은 ID
	private String clipUrl;        // S3에 업로드된 영상 URL
	private LocalDateTime endTime; // 종료 시각
}