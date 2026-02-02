package com.ssafy.be.domain.kiosk.dto.request;

import java.util.List;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class PaymentRequest {

  // analysisSessionId는 path variable로 전달되므로 제거
  private List<KioskItemDto> customerItems;
}
