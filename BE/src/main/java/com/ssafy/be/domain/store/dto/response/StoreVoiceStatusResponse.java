package com.ssafy.be.domain.store.dto.response;

import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class StoreVoiceStatusResponse {
  private String greetingVoiceUrl;
  private String suspiciousVoiceUrl;
  private String longTermStayVoiceUrl;
}
