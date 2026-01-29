package com.ssafy.be.domain.kiosk.dto.response;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class ProductSearchItemDto {

  private String barcode;
  private String name;
}
