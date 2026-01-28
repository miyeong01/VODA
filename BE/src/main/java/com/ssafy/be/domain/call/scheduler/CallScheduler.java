package com.ssafy.be.domain.call.scheduler;

import com.ssafy.be.domain.call.entity.Call;
import com.ssafy.be.domain.call.repository.CallRepository;
import com.ssafy.be.domain.notification.dto.CallSignal;
import com.ssafy.be.domain.notification.service.NotificationService;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.enums.CallStatus;
import com.ssafy.be.global.common.enums.CallType;
import java.time.LocalDateTime;
import java.util.List;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Component
@RequiredArgsConstructor
public class CallScheduler {

  private final CallRepository callRepository;
  private final NotificationService notificationService;

  @Scheduled(fixedDelay = 10000)
  @Transactional
  public void cleanupStaleCalls() {
    // 1. 기준: 현재시간 - 60초
    LocalDateTime cutoffTime = LocalDateTime.now().minusSeconds(60);

    // 2. 60초 지난 WAITING 상태 조회
    List<Call> staleCalls = callRepository.findAllByStatusAndCreatedAtBefore(
        CallStatus.WAITING,
        cutoffTime
    );

    if (staleCalls.isEmpty()) return;

    // 3. 강제 종료
    for (Call call : staleCalls) {
      call.timeout();
      Store store = call.getStore();
      String storeName = store.getName();
      log.info("타임아웃: callId={}", call.getCallId());

      // 점주에게 알림
      notificationService.sendToOwner(
          store.getStoreId(),
          CallSignal.of(
              CallType.CALL_MISSED,
              call.getCallId(),
              String.format("[%s] 고객의 호출에 응답하지 못했습니다.", storeName),
              null
          )
      );

      // 키오스크에게 알림
      notificationService.sendToKiosk(
          store.getStoreId(),
          CallSignal.of(
              CallType.CALL_MISSED, // ★ 키오스크는 이걸 받으면 '문자 남기기' 화면을 띄움
              call.getCallId(),
              "점주님이 응답할 수 없습니다.",
              null
          )
      );
    }
  }
}
