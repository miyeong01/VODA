package com.ssafy.be.domain.event.dto.response;

import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.video.entity.Video;
import java.time.LocalDateTime;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class EventDetailResponse {
  private Long eventId;
  private String category;
  private String aiMessage;
  private Integer aiScore;
  private LocalDateTime startDateTime;
  private LocalDateTime endDateTime;
  private String clipUrl;
  private String thumbnailUrl;
  private Long videoId;
  private String videoUrl;
  private LocalDateTime videoStartDateTime;
  private Integer duration;

  public static EventDetailResponse of(Event e) {
    Video v = e.getVideo();

    return EventDetailResponse.builder()
        .eventId(e.getEventId())
        .category(e.getCategory().name()) // Enum 이름 그대로
        .aiMessage(e.getAiMessage())
        .aiScore(e.getAiScore())
        .startDateTime(e.getStartDateTime())
        .endDateTime(e.getEndDateTime())
        .clipUrl(e.getClipUrl())
        .thumbnailUrl(e.getThumbnailUrl())
        .videoId(v != null ? v.getVideoId() : null)
        .videoUrl(v != null ? v.getVideoUrl() : null)
        .videoStartDateTime(v != null ? v.getStartDateTime() : null)
        .duration(v != null ? v.getDuration() : null)
        .build();
  }
}
