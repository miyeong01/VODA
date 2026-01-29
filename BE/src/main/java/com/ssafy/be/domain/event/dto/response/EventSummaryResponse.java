package com.ssafy.be.domain.event.dto.response;

import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.video.entity.Video;
import java.time.Duration;
import java.time.LocalDateTime;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class EventSummaryResponse {
  private Long eventId;
  private String category;
  private String aiMessage;
  private Integer aiScore;
  private LocalDateTime startDateTime;
  private Integer duration;
  private String thumbnailUrl;

  public static EventSummaryResponse of(Event e) {
    int durationSeconds = 0;

    if (e.getEndDateTime() != null) {
      long diff = Duration.between(e.getStartDateTime(), e.getEndDateTime()).toSeconds();
      durationSeconds = (int) diff;
    }

    return EventSummaryResponse.builder()
        .eventId(e.getEventId())
        .category(e.getCategory().name())
        .aiMessage(e.getAiMessage())
        .aiScore(e.getAiScore())
        .startDateTime(e.getStartDateTime())
        .duration(durationSeconds)
        .thumbnailUrl(e.getThumbnailUrl())
        .build();
  }
}
