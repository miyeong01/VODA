package com.ssafy.be.domain.notification.dto;

import com.ssafy.be.global.common.enums.CallType;
import lombok.Builder;
import lombok.Getter;

/**
 * 화상 통화 전용 신호 DTO (휘발성)
 * - DB 저장 안 함 -> alarmId, isRead 필요 없음
 * - 오직 "화면 이동"과 "연결"을 위한 데이터만 존재
 */
@Getter
@Builder
public class CallSignal {

  private String type;
  private Long callId;
  private String message;
  private Object data;

  public static CallSignal of(CallType type, Long callId, String message, Object data) {
    return CallSignal.builder()
        .type(type.name())
        .callId(callId)
        .message(message)
        .data(data)
        .build();
  }
}