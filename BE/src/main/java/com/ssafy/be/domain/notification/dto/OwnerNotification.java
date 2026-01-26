package com.ssafy.be.domain.notification.dto;

import java.time.LocalDateTime;
import lombok.Builder;
import lombok.Getter;

/**
 * 점주(Owner)용 알림 DTO
 * - 알림 발생 시 실시간 전송
 */
@Getter
@Builder
public class OwnerNotification {

  private Long alarmId;         // 알림 ID
  private Long eventId;         // 이벤트 ID
  private String type;          // 알림 타입 (THEFT, MISMATCH 등)
  private String message;       // 알림 메시지
  private LocalDateTime time;   // 발생 시간
  private boolean isRead;       // 읽음 여부

  public static OwnerNotification of(Long alarmId, Long eventId, String type, String message, LocalDateTime time) {
    return OwnerNotification.builder()
        .alarmId(alarmId)
        .eventId(eventId)
        .type(type)
        .message(message)
        .time(time)
        .isRead(false)
        .build();
  }
}
