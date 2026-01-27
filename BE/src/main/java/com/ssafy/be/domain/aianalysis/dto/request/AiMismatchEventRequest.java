package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import java.util.List;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class AiMismatchEventRequest extends AiEventBaseRequest {

  private List<DetectionItemDto> items;

  public AiMismatchEventRequest(String sessionId, String cameraRole, Integer aiScore,
      LocalDateTime startDateTime, String thumbnailUrl, List<DetectionItemDto> items) {
    super(sessionId, cameraRole, aiScore, startDateTime, thumbnailUrl);
    this.items = items;
  }
}
