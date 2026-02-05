package com.ssafy.be.domain.notification.dto;

import lombok.Builder;
import lombok.Getter;

/**
 * 키오스크용 알림 DTO
 * - 절도 의심 시 음성 URL 전송
 * - 고객호출 설정 포함
 */
@Getter
@Builder
public class KioskNotification {

  private String type;          // 알림 타입 (THEFT, MISMATCH 등)
  private Long eventId;         // 이벤트 ID
  private String voiceUrl;      // 재생할 음성 URL
  private String message;       // 표시할 메시지

  // 고객호출 설정 (THEFT 알림 시 포함)
  private Boolean enableCustomerCall;  // 고객호출 활성화 여부
  private String callStartTime;        // 호출 가능 시작 시간 (HH:mm 형식)
  private String callEndTime;          // 호출 가능 종료 시간 (HH:mm 형식)

  public static KioskNotification ofTheft(Long eventId, String voiceUrl, String message,
      Boolean enableCustomerCall, String callStartTime, String callEndTime) {
    return KioskNotification.builder()
        .type("THEFT")
        .eventId(eventId)
        .voiceUrl(voiceUrl)
        .message(message)
        .enableCustomerCall(enableCustomerCall)
        .callStartTime(callStartTime)
        .callEndTime(callEndTime)
        .build();
  }

  public static KioskNotification ofGreeting(String voiceUrl, String message) {
    return KioskNotification.builder()
        .type("GREETING")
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
