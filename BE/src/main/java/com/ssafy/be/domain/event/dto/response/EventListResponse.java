package com.ssafy.be.domain.event.dto.response;

import java.util.List;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class EventListResponse {
  private boolean hasNext;
  private List<EventSummaryResponse> events;
}