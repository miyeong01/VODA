package com.ssafy.be.domain.notification.dto;

import lombok.Builder;
import lombok.Getter;

/**
 * 키오스크용 알림 DTO
 * - 절도 의심 시 음성 URL 전송
 */
@Getter
@Builder
public class KioskNotification {

  private String type;          // 알림 타입 (THEFT, MISMATCH 등)
  private Long eventId;         // 이벤트 ID
  private String voiceUrl;      // 재생할 음성 URL
  private String message;       // 표시할 메시지

  public static KioskNotification ofTheft(Long eventId, String voiceUrl, String message) {
    return KioskNotification.builder()
        .type("THEFT")
        .eventId(eventId)
        .voiceUrl(voiceUrl)
        .message(message)
        .build();
  }

  public static KioskNotification ofMismatch(Long eventId, String message) {
    return KioskNotification.builder()
        .type("MISMATCH")
        .eventId(eventId)
        .message(message)
        .build();
  }
}
