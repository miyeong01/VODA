package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class AiVideoStartRequest {

  private String sessionId;
  private LocalDateTime startDateTime;
  private String cameraRole;
}
