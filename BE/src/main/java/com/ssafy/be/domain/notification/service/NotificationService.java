package com.ssafy.be.domain.notification.service;

import com.ssafy.be.domain.notification.dto.CallSignal;
import com.ssafy.be.domain.notification.dto.KioskNotification;
import com.ssafy.be.domain.notification.dto.OwnerNotification;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

/**
 * WebSocket 알림 전송 서비스
 * - Kiosk: /sub/kiosk/{storeId}
 * - Owner: /sub/owner/{storeId}
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class NotificationService {

  private final SimpMessagingTemplate messagingTemplate;

  private static final String KIOSK_DESTINATION = "/sub/kiosk/";
  private static final String OWNER_DESTINATION = "/sub/owner/";

  /**
   * 키오스크에 알림 전송
   */
  public void sendToKiosk(Long storeId, KioskNotification notification) {
    String destination = KIOSK_DESTINATION + storeId;
    messagingTemplate.convertAndSend(destination, notification);
    log.info("Kiosk 알림 전송: storeId={}, type={}, eventId={}",
        storeId, notification.getType(), notification.getEventId());
  }

  /**
   * 점주(Owner)에게 알림 전송
   */
  public void sendToOwner(Long storeId, OwnerNotification notification) {
    String destination = OWNER_DESTINATION + storeId;
    messagingTemplate.convertAndSend(destination, notification);
    log.info("Owner 알림 전송: storeId={}, type={}, alarmId={}",
        storeId, notification.getType(), notification.getAlarmId());
  }

  /**
   * 키오스크에 통화 신호 전송 (수락/거절/종료 시)
   */
  public void sendToKiosk(Long storeId, CallSignal signal) {
    String destination = KIOSK_DESTINATION + storeId;
    messagingTemplate.convertAndSend(destination, signal);
    log.info("📞 Call Signal -> Kiosk: storeId={}, type={}", storeId, signal.getType());
  }

  /**
   * 점주에게 통화 신호 전송 (요청/종료 시)
   */
  public void sendToOwner(Long storeId, CallSignal signal) {
    String destination = OWNER_DESTINATION + storeId;
    messagingTemplate.convertAndSend(destination, signal);
    log.info("Owner 알림 전송: storeId={}, type={}}", storeId, signal.getType());
  }

  /**
   * 양쪽에게 알림 전송 (종료 시)
   */
  public void sendCallSignal(Long storeId, CallSignal signal) {
    String destination = OWNER_DESTINATION + storeId;
    messagingTemplate.convertAndSend(destination, signal);
    log.info("통화 요청 전송: storeId={}, type={}", storeId, signal.getType());
  }
}
