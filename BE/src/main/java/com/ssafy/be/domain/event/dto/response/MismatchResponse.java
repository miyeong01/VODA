package com.ssafy.be.domain.event.dto.response;

import java.util.List;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class MismatchResponse {
  private List<MismatchItemResponse> items;

  @Getter
  @Builder
  public static class MismatchItemResponse {
    private String name;        // 상품명
    private Integer count;      // 결제 수량
    private Integer aiCount;    // AI 인식 수량
    private String barcode;     // 바코드
    private Boolean isMismatch; // 불일치 여부 (count != aiCount)
  }
}