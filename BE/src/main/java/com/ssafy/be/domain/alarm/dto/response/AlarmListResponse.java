package com.ssafy.be.domain.alarm.dto.response;

import java.util.List;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class AlarmListResponse {

  private List<AlarmResponse> alarms;
  private Long nextCursor;
  private boolean hasNext;

  public static AlarmListResponse of(List<AlarmResponse> alarms, Long nextCursor, boolean hasNext) {
    return AlarmListResponse.builder()
        .alarms(alarms)
        .nextCursor(nextCursor)
        .hasNext(hasNext)
        .build();
  }
}