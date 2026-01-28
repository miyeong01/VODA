package com.ssafy.be.domain.call.dto.response;

import com.ssafy.be.domain.call.entity.Call;
import com.ssafy.be.global.common.enums.CallStatus;
import java.time.LocalDateTime;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class CallResponse {

  private Long callId;
  private String sessionId;
  private CallStatus status;
  private LocalDateTime timestamp;

  public static CallResponse of(Call call) {
    return CallResponse.builder()
        .callId(call.getCallId())
        .sessionId(call.getSessionId())
        .status(call.getStatus())
        .timestamp(resolveTimestamp(call))
        .build();
  }

  private static LocalDateTime resolveTimestamp(Call call) {
    return switch (call.getStatus()) {
      case WAITING -> call.getCreatedAt();      // 요청 시간
      case ACTIVE -> call.getConnectedAt();     // 연결 시간
      case REJECTED -> call.getEndedAt();       // 거절 시간
      case TIMEOUT -> call.getEndedAt();
      case COMPLETED -> call.getEndedAt();      // 종료 시간
    };
  }
}
