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
  private final Long nextCursor;
  private final Boolean hasNext;

  public static VideoListResponse of(List<VideoResponse> videos, Long nextCursor, boolean hasNext) {
    return VideoListResponse.builder()
        .videos(videos)
        .nextCursor(nextCursor)
        .hasNext(hasNext)
        .build();
  }
}