package com.ssafy.be.domain.kiosk.dto.request;

import java.util.List;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class PaymentRequest {

  private String analysisSessionId;
  private List<KioskItemDto> customerItems;
}
