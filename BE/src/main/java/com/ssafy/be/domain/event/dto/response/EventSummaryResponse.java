package com.ssafy.be.domain.event.dto.response;

import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.util.S3UrlUtil;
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
  private Boolean errorCheck;
  private String errorComment;

  public static EventSummaryResponse of(Event e, S3UrlUtil s3UrlUtil) {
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
        .thumbnailUrl(s3UrlUtil.toUrl(e.getThumbnailUrl())) // S3 키 → CloudFront URL
        .errorCheck(e.getErrorCheck())
        .errorComment(e.getErrorComment())
        .build();
  }
}
