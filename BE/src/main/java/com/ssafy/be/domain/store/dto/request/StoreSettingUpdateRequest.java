package com.ssafy.be.domain.store.dto.request;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.time.LocalTime;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class StoreSettingUpdateRequest {

  @NotBlank(message = "점포명은 필수입니다.")
  @Size(max = 100, message = "점포명은 100자를 넘을 수 없습니다.")
  private String name;

  @NotBlank(message = "점포 위치는 필수입니다.")
  @Size(max = 255, message = "점포명은 255자를 넘을 수 없습니다.")
  private String location;

  @Size(max = 255, message = "인사 메시지는 255자를 넘을 수 없습니다.")
  private String greetingMsg;

  @Size(max = 255, message = "의심 행동 경고 메시지는 255자를 넘을 수 없습니다.")
  private String suspiciousMsg;

  @Size(max = 255, message = "장기 체류 안내 메시지는 255자를 넘을 수 없습니다.")
  private String longTermStayMsg;

  private Boolean enableRealtimeAlarm;
  private Boolean enableCustomerCall;

  private LocalTime callStartTime; // HH:mm
  private LocalTime callEndTime;   // HH:mm
}