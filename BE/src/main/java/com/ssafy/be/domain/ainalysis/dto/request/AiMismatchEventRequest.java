package com.ssafy.be.domain.ainalysis.dto.request;

import java.time.LocalDateTime;
import java.util.List;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class AiMismatchEventRequest extends AiEventBaseRequest {

  private List<DetectionItemDto> items;

  public AiMismatchEventRequest(String sessionId, String cameraRole, Integer aiScore,
      LocalDateTime startDateTime, List<DetectionItemDto> items) {
    super(sessionId, cameraRole, aiScore, startDateTime);
    this.items = items;
  }
}
