package com.ssafy.be.domain.event.dto.request;

import com.ssafy.be.domain.event.entity.EventCategory;
import java.time.LocalDate;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.springframework.format.annotation.DateTimeFormat;

@Getter
@Setter
@NoArgsConstructor
public class EventListRequest {
  private EventCategory type;   // THEFT, MISMATCH, LONGTERM, NORMAL

  @DateTimeFormat(pattern = "yyyy-MM-dd")
  private LocalDate startDate;  // YYYY-MM-DD

  @DateTimeFormat(pattern = "yyyy-MM-dd")
  private LocalDate endDate;    // YYYY-MM-DD

  private Long lastEventId;     // 마지막으로 조회된 ID (커서)
  private Integer size = 10;    // 기본값 10
}
