package com.ssafy.be.domain.kiosk.dto.response;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class DetectedItemDto {

  private String name;
  private Integer count;
}
