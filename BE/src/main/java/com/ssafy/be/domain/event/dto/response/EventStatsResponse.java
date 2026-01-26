package com.ssafy.be.domain.event.dto.response;

import java.util.List;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class EventStatsResponse {
  private Integer totalCount; // 전체 사건 수
  private List<CategoryStat> stats; // 유형별 통계 리스트

  @Getter
  @AllArgsConstructor
  public static class CategoryStat {
    private String category; // THEFT, MISMATCH 등
    private Long count; // 발생 건수
  }
}
