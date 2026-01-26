package com.ssafy.be.domain.store.dto.response;

import com.ssafy.be.domain.store.entity.Store;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class StoreCreateResponse {
  private Long storeId;
  private String name;
}
