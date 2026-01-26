package com.ssafy.be.domain.video.dto.response;

import com.ssafy.be.domain.video.entity.Video;
import java.time.LocalDateTime;
import java.util.List;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
@AllArgsConstructor
public class VideoResponse {
  private final Long videoId;
  private final LocalDateTime startDateTime;
  private final LocalDateTime endDateTime;
  private final Integer duration;
  private final List<String> categories;
  private final String videoUrl;
  private final String thumbnailUrl;

  public static VideoResponse of(Video video, List<String> categories, String thumbnailUrl) {
    return VideoResponse.builder()
        .videoId(video.getVideoId())
        .startDateTime(video.getStartDateTime())
        .endDateTime(video.getStartDateTime().plusSeconds(video.getDuration()))
        .duration(video.getDuration())
        .categories(categories)
        .videoUrl(video.getVideoUrl())
        .thumbnailUrl(thumbnailUrl)
        .build();
  }
}
