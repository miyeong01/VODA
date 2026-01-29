package com.ssafy.be.domain.event.dto.response;

import com.ssafy.be.domain.alarm.dto.response.AlarmListResponse;
import com.ssafy.be.domain.alarm.dto.response.AlarmResponse;
import java.util.List;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class EventListResponse {
  private boolean hasNext;
  private Long nextCursor;
  private List<EventSummaryResponse> events;

  public static EventListResponse of(List<EventSummaryResponse> events, Long nextCursor, boolean hasNext) {
    return EventListResponse.builder()
        .events(events)
        .nextCursor(nextCursor)
        .hasNext(hasNext)
        .build();
  }
}