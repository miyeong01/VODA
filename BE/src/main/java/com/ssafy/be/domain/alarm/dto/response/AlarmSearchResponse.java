package com.ssafy.be.domain.alarm.dto.response;

import java.util.List;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class AlarmSearchResponse {

  private List<AlarmResponse> alarms;
  private boolean hasNext;

  public static AlarmSearchResponse of(List<AlarmResponse> alarms, boolean hasNext) {
    return AlarmSearchResponse.builder()
        .alarms(alarms)
        .hasNext(hasNext)
        .build();
  }
}