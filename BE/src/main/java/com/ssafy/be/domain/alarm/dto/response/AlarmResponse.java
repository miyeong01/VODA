package com.ssafy.be.domain.alarm.dto.response;

import com.fasterxml.jackson.annotation.JsonFormat;
import com.ssafy.be.domain.alarm.entity.Alarm;
import java.time.LocalDateTime;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class AlarmResponse {

  private Long alarmId;

  @JsonFormat(shape = JsonFormat.Shape.STRING, pattern = "yyyy-MM-dd'T'HH:mm:ss")
  private LocalDateTime time;

  private String message;
  private Boolean isRead;
  private Long eventId;

  @JsonFormat(shape = JsonFormat.Shape.STRING, pattern = "yyyy-MM-dd'T'HH:mm:ss")
  private LocalDateTime createdAt;

  public static AlarmResponse of(Alarm alarm) {
    return AlarmResponse.builder()
        .alarmId(alarm.getAlarmId())
        .time(alarm.getTime())
        .message(alarm.getMessage())
        .isRead(alarm.isRead())
        .eventId(alarm.getEvent().getEventId())
        .createdAt(alarm.getCreatedAt())
        .build();
  }
}