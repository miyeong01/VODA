package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class AiMismatchEndRequest {

  private String analysisSessionId;
  private String hallClipUrl;
  private String kioskClipUrl;
  private LocalDateTime endDateTime;
  private String thumbnailUrl;
}
