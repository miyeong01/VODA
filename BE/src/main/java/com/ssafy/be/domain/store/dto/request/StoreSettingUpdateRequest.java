package com.ssafy.be.domain.store.dto.request;

import java.time.LocalTime;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class StoreSettingUpdateRequest {
  private String name;
  private String location;
  private String greetingMsg;
  private String suspiciousMsg;
  private String longTermStayMsg;
  private Boolean enableRealtimeAlarm;
  private Boolean enableCustomerCall;
  private LocalTime callStartTime; // HH:mm
  private LocalTime callEndTime;   // HH:mm
}