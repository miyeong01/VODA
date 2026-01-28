package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class AiVideoEndRequest {

  private String sessionId;
  private String cameraRole;
  private String videoUrl;
  private String thumbnailUrl;
  private LocalDateTime startDateTime;
  private Integer duration;
}
