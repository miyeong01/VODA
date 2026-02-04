package com.ssafy.be.domain.alarm.service;

import com.ssafy.be.domain.alarm.dto.request.AlarmListRequest;
import com.ssafy.be.domain.alarm.dto.response.AlarmResponse;
import com.ssafy.be.domain.alarm.dto.response.AlarmListResponse;
import com.ssafy.be.domain.alarm.entity.Alarm;
import com.ssafy.be.domain.alarm.exception.AlarmNotFoundException;
import com.ssafy.be.domain.alarm.repository.AlarmRepository;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.notification.dto.OwnerNotification;
import com.ssafy.be.domain.notification.service.NotificationService;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.domain.store.exception.StoreAccessDeniedException;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import java.time.LocalDateTime;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true) // 기본적으로 읽기 전용으로 설정하여 성능 최적화
public class AlarmService {

  private final AlarmRepository alarmRepository;
  private final StoreRepository storeRepository;
  private final NotificationService notificationService;

  /**
   * 1-1. 알림 생성만 (WebSocket 전송 없이)
   */
  @Transactional
  public Alarm createAlarmOnly(Store store, Event event, String message) {
    Alarm alarm = Alarm.of(message, store, event, LocalDateTime.now());
    alarmRepository.save(alarm);
    log.info("알림 레코드 생성 (WebSocket 전송 안 함): alarmId={}, eventId={}", alarm.getAlarmId(), event.getEventId());
    return alarm;
  }

  /**
   * 1-2. 알림 생성 및 Owner에게 WebSocket 알림 전송
   */
  @Transactional
  public Alarm createAlarm(Store store, Event event, String message) {
    // ✅ 현재 시각(KST)을 사용하여 알림 생성
    Alarm alarm = Alarm.of(message, store, event, LocalDateTime.now());
    alarmRepository.save(alarm);

    // Owner에게 WebSocket 알림 전송
    OwnerNotification notification = OwnerNotification.of(
        alarm.getAlarmId(),
        event.getEventId(),
        event.getCategory().name(),
        message,
        alarm.getTime()
    );
    notificationService.sendToOwner(store.getStoreId(), notification);

    return alarm;
  }

  /**
   * 2. 알림 목록 조회 (무한 스크롤 / Slice)
   */
  public AlarmListResponse getAlarms(Long userId, AlarmListRequest request) {
    // 점포 검증 및 권한 체크
    Store store = validateStoreAndAccess(request.getStoreId(), userId);

    // Pageable 생성
    PageRequest pageRequest = PageRequest.of(0, request.getSize());

    LocalDateTime lastAlarmTime = null;
    if (request.getLastAlarmId() != null) {
      // "마지막으로 본 알림이 200번이야? 걔가 언제 왔던 애인지 확인해보자"
      Alarm lastAlarm = alarmRepository.findById(request.getLastAlarmId()).orElse(null);
      if (lastAlarm != null) {
        lastAlarmTime = lastAlarm.getTime();
      }
    }

    // Slice로 데이터 조회 (안 읽은 것만)
    Slice<Alarm> alarmSlice = alarmRepository.findAlarms(
        store.getStoreId(),
        lastAlarmTime,
        pageRequest
    );

    // nextCursor 계산 (Slice 목록의 맨 마지막 ID)
    Long nextCursor = null;
    if (!alarmSlice.getContent().isEmpty()) {
      nextCursor = alarmSlice.getContent()
          .get(alarmSlice.getContent().size() - 1)
          .getAlarmId();
    }

    // DTO 변환
    List<AlarmResponse> alarmDtos = alarmSlice.getContent().stream()
        .map(AlarmResponse::of)
        .collect(Collectors.toList());

    return AlarmListResponse.of(alarmDtos, nextCursor, alarmSlice.hasNext());
  }

  /**
   * 3. 안 읽은 알림 개수 조회 (배지 카운트용)
   */
  public long getUnreadCount(Long userId, Long storeId) {
    validateStoreAndAccess(storeId, userId);
    return alarmRepository.countByStore_StoreIdAndIsReadFalse(storeId);
  }

  /**
   * 4. 단건 알림 읽음 처리
   */
  @Transactional
  public void markAsRead(Long userId, Long alarmId) {
    Alarm alarm = alarmRepository.findById(alarmId)
        .orElseThrow(AlarmNotFoundException::new);

    // 알림의 주인(점포)이 맞는지 검증
    validateStoreAndAccess(alarm.getStore().getStoreId(), userId);

    alarm.markAsRead();
  }

  /**
   * 5. 전체 알림 읽음 처리 (모두 읽음)
   */
  @Transactional
  public void markAllAsRead(Long userId, Long storeId) {
    validateStoreAndAccess(storeId, userId);
    alarmRepository.markAllAsReadByStoreId(storeId);
  }

  /**
   * 공통 검증 로직: 점포 존재 여부 및 유저 접근 권한 확인
   */
  private Store validateStoreAndAccess(Long storeId, Long userId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
    return store;
  }
}