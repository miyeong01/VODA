package com.ssafy.be.domain.event.dto.request;

import com.ssafy.be.domain.event.entity.EventCategory;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Positive;
import java.time.LocalDate;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.springframework.format.annotation.DateTimeFormat;

@Getter
@Setter
@NoArgsConstructor
public class EventListRequest {
  private EventCategory type;   // THEFT, MISMATCH, LONGTERM

  @DateTimeFormat(pattern = "yyyy-MM-dd")
  private LocalDate startDate;  // YYYY-MM-DD

  @DateTimeFormat(pattern = "yyyy-MM-dd")
  private LocalDate endDate;    // YYYY-MM-DD

  private Long lastEventId;     // 마지막으로 조회된 ID (커서)

  @Positive(message = "조회 개수는 1 이상이어야 합니다.")
  @Max(value = 100, message = "한 번에 최대 100개까지만 조회할 수 있습니다.")
  private Integer size = 10;    // 기본값 10
}
