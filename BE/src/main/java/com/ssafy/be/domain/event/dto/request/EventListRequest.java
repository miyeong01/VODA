package com.ssafy.be.domain.event.dto.request;

import com.ssafy.be.global.common.enums.EventType;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Positive;
import java.time.LocalDate;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.springframework.format.annotation.DateTimeFormat;

@Builder
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class EventListRequest {
  private EventType type;   // THEFT, MISMATCH, LONGTERM

  private Long lastEventId;     // 마지막으로 조회된 ID (커서)

  @Positive(message = "조회 개수는 1 이상이어야 합니다.")
  @Max(value = 100, message = "한 번에 최대 100개까지만 조회할 수 있습니다.")
  @Builder.Default
  private Integer size = 10;    // 기본값 10

  @Builder.Default
  @DateTimeFormat(pattern = "yyyy-MM-dd")
  private LocalDate searchDate = LocalDate.now();
}
