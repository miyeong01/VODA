package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import java.util.List;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class AiMismatchEventRequest {

  private Long videoId;
  private String sessionId;
  private LocalDateTime startDateTime;
  private List<DetectionItemDto> items;

  public AiMismatchEventRequest(Long videoId, String sessionId, LocalDateTime startDateTime, List<DetectionItemDto> items) {
    this.videoId = videoId;
    this.sessionId = sessionId;
    this.startDateTime = startDateTime;
    this.items = items;
  }
}
