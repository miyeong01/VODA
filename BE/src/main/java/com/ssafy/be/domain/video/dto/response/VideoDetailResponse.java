package com.ssafy.be.domain.video.dto.response;

import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.enums.EventType;
import com.ssafy.be.global.common.util.S3UrlUtil;
import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class VideoDetailResponse {
  private Long videoId;
  private String videoUrl;
  private LocalDateTime videoStartDateTime;
  private Integer duration;
  private List<EventInfo> events;

  @Getter
  @Builder
  public static class EventInfo {
    private Long eventId;
    private String category;
    private LocalDateTime startDateTime;
    private LocalDateTime endDateTime;
    private Boolean errorCheck;
    private String errorComment;
  }

  public static VideoDetailResponse of(Video video, S3UrlUtil s3UrlUtil) {
    List<EventInfo> events = video.getEvents().stream()
        .map(e -> EventInfo.builder()
            .eventId(e.getEventId())
            .category(e.getCategory().name())
            .startDateTime(e.getStartDateTime())
            .endDateTime(e.getEndDateTime())
            .errorCheck(e.getErrorCheck())
            .errorComment(e.getErrorComment())
            .build())
        .collect(Collectors.toList());

    return VideoDetailResponse.builder()
        .videoId(video.getVideoId())
        .videoUrl(s3UrlUtil.toUrl(video.getVideoUrl())) // S3 키 → CloudFront URL
        .videoStartDateTime(video.getStartDateTime())
        .duration(video.getDuration())
        .events(events)
        .build();
  }
}