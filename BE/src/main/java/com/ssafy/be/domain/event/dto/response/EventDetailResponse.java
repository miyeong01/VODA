package com.ssafy.be.domain.event.dto.response;

import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.enums.EventType;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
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
  private LocalDateTime videoStartDateTime;
  private Integer duration;

  @Builder.Default
  private List<VideoInfo> videos = new ArrayList<>();

  @Getter
  @Builder
  public static class VideoInfo {
    private String cameraRole;
    private String clipUrl;
  }

  public static EventDetailResponse of(Event e) {
    Video v = e.getVideo();
    List<VideoInfo> videoList = new ArrayList<>();

    // 공통
    if (e.getClipUrl() != null && !e.getClipUrl().isEmpty()) {
      videoList.add(VideoInfo.builder()
          .cameraRole("MAIN_HALL")
          .clipUrl(e.getClipUrl())
          .build());
    }

    // MISMATCH인 경우
    if (e.getCategory() == EventType.MISMATCH) {
      if (e.getKioskClipUrl() != null && !e.getKioskClipUrl().isEmpty()) {
        videoList.add(VideoInfo.builder()
            .cameraRole("KIOSK")
            .clipUrl(e.getKioskClipUrl())
            .build());
      }
    }

    return EventDetailResponse.builder()
        .eventId(e.getEventId())
        .category(e.getCategory().name())
        .aiMessage(e.getAiMessage())
        .aiScore(e.getAiScore())
        .startDateTime(e.getStartDateTime())
        .endDateTime(e.getEndDateTime())
        .videoStartDateTime(v != null ? v.getStartDateTime() : null)
        .duration(v != null ? v.getDuration() : null)
        .videos(videoList)
        .build();
  }
}
