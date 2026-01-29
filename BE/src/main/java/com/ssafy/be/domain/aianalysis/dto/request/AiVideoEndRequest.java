package com.ssafy.be.domain.aianalysis.dto.request;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class AiVideoEndRequest {

  private Long videoId;
  private String videoUrl;
  private Integer duration;
}
