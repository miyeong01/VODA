package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public abstract class AiEventBaseRequest {

  private String sessionId;
  private String cameraRole;
  private Integer aiScore;
  private LocalDateTime startDateTime;
  private String thumbnailUrl;
}
