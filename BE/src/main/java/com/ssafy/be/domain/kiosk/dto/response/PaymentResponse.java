package com.ssafy.be.domain.kiosk.dto.response;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

import java.util.List;

@Getter
@Builder
@AllArgsConstructor
public class PaymentResponse {

  private boolean success;
  private boolean hasMismatch;
  private Long eventId;
  private List<MismatchItemDto> mismatchItems;

  @Getter
  @Builder
  @AllArgsConstructor
  public static class MismatchItemDto {
    private String name;
    private Integer aiCount;
    private Integer customerCount;
  }
}
