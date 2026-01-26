package com.ssafy.be.domain.kiosk.entity;

public enum AnalysisStatus {
  PENDING,          // 분석 대기 중
  PAYMENT_CHECKED,  // 결제하기 완료 (불일치 확인됨)
  COMPLETED,        // 결제확인 완료
  EXPIRED           // 만료됨
}
