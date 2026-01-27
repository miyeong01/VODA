package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class AiTheftEventRequest extends AiEventBaseRequest {

  public AiTheftEventRequest(String sessionId, String cameraRole, Integer aiScore, LocalDateTime startDateTime, String thumbnailUrl) {
    super(sessionId, cameraRole, aiScore, startDateTime, thumbnailUrl);
  }
}
