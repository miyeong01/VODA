package com.ssafy.be.domain.store.dto.response;

import com.ssafy.be.domain.store.entity.Store;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class StoreSummaryResponse {

  private Long storeId;
  private String name;
  private String location;
  private Integer cameraCount;

  public static StoreSummaryResponse of(Store store, Integer cameraCount) {
    return StoreSummaryResponse.builder()
        .storeId(store.getStoreId())
        .name(store.getName())
        .location(store.getLocation())
        .cameraCount(cameraCount)
        .build();
  }
}
