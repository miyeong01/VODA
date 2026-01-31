package com.ssafy.be.domain.store.dto.response;

import com.ssafy.be.domain.store.entity.Store;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class StoreSummaryResponse {

  private Long storeId;
  private String sessionId;
  private String name;
  private String location;
  private Integer cameraCount;

  @com.fasterxml.jackson.annotation.JsonProperty("session_id")
  private String sessionId;

  public static StoreSummaryResponse of(Store store, Integer cameraCount) {
    return StoreSummaryResponse.builder()
        .storeId(store.getStoreId())
        .sessionId(store.getSessionId())
        .name(store.getName())
        .location(store.getLocation())
        .cameraCount(cameraCount)
        .sessionId(store.getSessionId())
        .build();
  }
}
