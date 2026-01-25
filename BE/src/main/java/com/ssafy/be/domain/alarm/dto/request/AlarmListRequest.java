package com.ssafy.be.domain.alarm.dto.request;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@NoArgsConstructor
public class AlarmListRequest {

  @NotNull(message = "점포 ID는 필수입니다.")
  private Long storeId;      // 필수

  private Long lastAlarmId;  // 마지막으로 조회된 ID (커서)

  @Positive(message = "조회 개수는 1 이상이어야 합니다.")
  @Max(value = 100, message = "한 번에 최대 100개까지만 조회할 수 있습니다.")
  private Integer size = 10; // 기본값 10
}