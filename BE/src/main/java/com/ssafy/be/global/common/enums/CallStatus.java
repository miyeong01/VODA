package com.ssafy.be.global.common.enums;

public enum CallStatus {
  WAITING,    // 대기 중 (키오스크 요청 옴)
  ACTIVE,     // 통화 중 (점주가 수락함)
  REJECTED,   // 거절됨 OR 타임아웃 (점주 거절 / 60초 초과)
  COMPLETED   // 통화 종료 (정상 종료)
}