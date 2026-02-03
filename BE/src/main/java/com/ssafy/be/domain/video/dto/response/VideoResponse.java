package com.ssafy.be.domain.video.dto.response;

import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.util.S3UrlUtil;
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

  public static VideoResponse of(Video video, List<String> categories, S3UrlUtil s3UrlUtil) {
    Integer duration = video.getDuration();
    LocalDateTime endDateTime = duration != null 
        ? video.getStartDateTime().plusSeconds(duration)
        : video.getStartDateTime(); // 녹화 완료 전이면 startDateTime 사용
    
    return VideoResponse.builder()
        .videoId(video.getVideoId())
        .startDateTime(video.getStartDateTime())
        .endDateTime(endDateTime)
        .duration(duration != null ? duration : 0) // 녹화 완료 전이면 0
        .categories(categories)
        .videoUrl(s3UrlUtil.toUrl(video.getVideoUrl())) // S3 키 → CloudFront URL
        .build();
  }
}
