package com.ssafy.be.domain.alarm.dto.request;

import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@NoArgsConstructor
public class AlarmSearchRequest {
  private Long storeId;      // 필수
  private Long lastAlarmId;  // 마지막으로 조회된 ID (커서)
  private Integer size = 10; // 기본값 10
}