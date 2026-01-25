package com.ssafy.be.domain.kiosk.dto.request;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class CustomerItemDto {

  private String name;
  private Integer count;
}
