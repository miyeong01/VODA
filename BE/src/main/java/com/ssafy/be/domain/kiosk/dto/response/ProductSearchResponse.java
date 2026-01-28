package com.ssafy.be.domain.kiosk.dto.response;

import java.util.List;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
@AllArgsConstructor
public class ProductSearchResponse {

  private List<ProductSearchItemDto> items;
  private boolean hasNext;
}
