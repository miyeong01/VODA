package com.ssafy.be.domain.kiosk.dto.request;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.util.List;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class PaymentRequest {

  private String analysisSessionId;
  private List<CustomerItemDto> customerItems;
}
