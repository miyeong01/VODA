package com.ssafy.be.domain.aianalysis.dto.request;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class DetectionItemDto {

  private String barcode;
  private Integer count;
  private Integer aiCount;
}
