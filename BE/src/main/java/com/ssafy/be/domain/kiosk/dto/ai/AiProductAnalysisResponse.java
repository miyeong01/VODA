package com.ssafy.be.domain.kiosk.dto.ai;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.util.List;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class AiProductAnalysisResponse {

  private List<DetectedProduct> items;

  @Getter
  @NoArgsConstructor
  @AllArgsConstructor
  public static class DetectedProduct {
    private String name;
    private Integer count;
  }
}
