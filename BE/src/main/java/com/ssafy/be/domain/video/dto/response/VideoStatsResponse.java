package com.ssafy.be.domain.video.dto.response;

import java.util.List;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
@AllArgsConstructor
public class VideoStatsResponse {
  private final Integer totalCount;
  private final List<CategoryStat> stats;

  @Getter
  @AllArgsConstructor
  public static class CategoryStat {
    private final String category; // ALL, THEFT, MISMATCH, LONGTERM, NORMAL
    private final long count;
  }

  public static VideoStatsResponse of(long totalCount, List<CategoryStat> stats) {
    return VideoStatsResponse.builder()
        .totalCount((int) totalCount)
        .stats(stats)
        .build();
  }
}
