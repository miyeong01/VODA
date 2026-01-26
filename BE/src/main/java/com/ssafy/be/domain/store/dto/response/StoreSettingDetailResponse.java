package com.ssafy.be.domain.store.dto.response;

import java.time.LocalTime;
import lombok.Builder;
import lombok.Getter;
import java.util.List;

@Getter
@Builder
public class StoreSettingDetailResponse {
  private CurrentStoreDetail currentStore; // [A] 선택된 점포의 상세 설정
  private List<StoreSummaryResponse> myStores; // [B] 점주 소유 전체 점포 목록

  @Getter
  @Builder
  public static class CurrentStoreDetail {
    private String name;                   // 점포 이름
    private String location;               // 점포 위치
    private String greetingMsg;            // 입장 인사말
    private String greetingVoiceUrl;       // 입장 음성 경로
    private String suspiciousMsg;          // 의심 행동 경고 문구
    private String suspiciousVoiceUrl;     // 의심 음성 경로
    private String longTermStayMsg;        // 장기 체류 경고 문구
    private String longTermStayVoiceUrl;   // 장기 체류 음성 경로
    private Boolean enableRealtimeAlarm;   // 실시간 알림 활성화
    private Boolean enableCustomerCall;    // 고객 호출 활성화
    private LocalTime callStartTime;          // 호출 가능 시작 시간 (HH:mm)
    private LocalTime callEndTime;            // 호출 가능 종료 시간 (HH:mm)
  }
}
