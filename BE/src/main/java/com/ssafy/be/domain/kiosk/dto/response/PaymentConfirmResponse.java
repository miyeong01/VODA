package com.ssafy.be.domain.kiosk.dto.response;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
@AllArgsConstructor
public class PaymentConfirmResponse {

  private boolean success;
  private Long eventId;      // 불일치 이벤트 ID (불일치가 없으면 null)
  private String message;
}
