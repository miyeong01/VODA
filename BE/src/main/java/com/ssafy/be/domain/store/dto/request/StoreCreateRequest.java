package com.ssafy.be.domain.store.dto.request;

import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class StoreCreateRequest {
  private String name;
  private String location;
}
