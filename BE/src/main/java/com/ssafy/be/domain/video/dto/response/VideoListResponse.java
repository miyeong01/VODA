package com.ssafy.be.domain.video.dto.response;

import java.util.List;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
@AllArgsConstructor
public class VideoListResponse {
  private final List<VideoResponse> videos;
  private final Boolean hasNext;

  public static VideoListResponse of(List<VideoResponse> videos, boolean hasNext) {
    return VideoListResponse.builder()
        .videos(videos)
        .hasNext(hasNext)
        .build();
  }
}