package com.ssafy.be.domain.kiosk.dto.request;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class PaymentEndRequest {
	private String sessionId;
	private Boolean hasMismatch;

}
