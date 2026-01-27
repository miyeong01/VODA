package com.ssafy.be.domain.aianalysis.dto.request;

import java.time.LocalDateTime;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class AiEventEndRequest {

  private Long eventId;
  private String clipUrl;
  private LocalDateTime endDateTime;
  private String thumbnailUrl;
}
