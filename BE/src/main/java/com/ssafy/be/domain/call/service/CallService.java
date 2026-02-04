package com.ssafy.be.domain.call.service;

import com.ssafy.be.domain.call.dto.response.CallResponse;
import com.ssafy.be.domain.call.entity.Call;
import com.ssafy.be.domain.call.exception.CallAlreadyExistsException;
import com.ssafy.be.domain.call.exception.CallNotFoundException;
import com.ssafy.be.domain.call.repository.CallRepository;
import com.ssafy.be.domain.notification.dto.CallSignal;
import com.ssafy.be.domain.notification.service.NotificationService;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreAccessDeniedException;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.global.common.enums.CallStatus;
import com.ssafy.be.global.common.enums.CallType;
import java.util.List;
import java.util.Optional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
@Transactional
public class CallService {

  private final CallRepository callRepository;
  private final StoreRepository storeRepository;
  private final NotificationService notificationService;

  /**
   * 통화 요청 (Kiosk->Owner)
   */
  public CallResponse requestCall(Long storeId) {
    // 1. 이미 통화 중인지 먼저 확인
    checkExistingCall(storeId);

    // 2. 매장 조회
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    // 3. DB 저장 - 양방향 통화는 매번 새로운 세션ID 생성 (다른 WebRTC 흐름과 분리)
    String callSessionId = "call-" + java.util.UUID.randomUUID().toString();
    Call call = Call.builder()
        .store(store)
        .sessionId(callSessionId)
        .build();

    Call savedCall = callRepository.save(call);
    CallResponse response = CallResponse.of(savedCall);

    // 4. 점주에게 알림 전송
    notificationService.sendToOwner(storeId, CallSignal.of(
        CallType.CALL_REQUEST,
        savedCall.getCallId(),
        "고객이 통화를 요청합니다.",
        response
    ));

    log.info("통화 요청 발생: storeId={}, callId={}", storeId, savedCall.getCallId());
    return response;
  }

  /**
   * 통화 수락 (Owner->Kiosk)
   */
  public CallResponse acceptCall(Long userId, Long callId) {
    Call call = findCall(callId);

    if (!call.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 1. 상태 변경
    call.accept();

    CallResponse response = CallResponse.of(call);

    // 2. 키오스크에게 알림 전송
    notificationService.sendToKiosk(call.getStore().getStoreId(), CallSignal.of(
        CallType.CALL_ACCEPTED,
        call.getCallId(),
        "점주님과 연결되었습니다.",
        response
    ));

    log.info("통화 수락: callId={}", callId);
    return response;
  }

  /**
   * 통화 거절 (Owner->Kiosk)
   */
  public CallResponse rejectCall(Long userId, Long callId) {
    Call call = findCall(callId);

    if (!call.getStore().getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 1. 상태 변경
    call.reject();

    CallResponse response = CallResponse.of(call);

    // 2. 키오스크에게 알림 전송
    notificationService.sendToKiosk(call.getStore().getStoreId(), CallSignal.of(
        CallType.CALL_REJECTED,
        call.getCallId(),
        "점주님이 호출을 거절했습니다.",
        response
    ));

    log.info("통화 거절: callId={}", callId);
    return response;
  }

  /**
   * 통화 취소 (Kiosk->Owner) - 타임아웃 등으로 Kiosk가 취소
   */
  public CallResponse cancelCall(Long callId) {
    Call call = findCall(callId);

    // 1. 상태 변경 (거절과 동일)
    call.reject();

    CallResponse response = CallResponse.of(call);

    // 2. 점주에게 취소 알림 전송
    notificationService.sendToOwner(call.getStore().getStoreId(), CallSignal.of(
        CallType.CALL_REJECTED,
        call.getCallId(),
        "고객이 통화 요청을 취소했습니다.",
        response
    ));

    log.info("통화 취소 (Kiosk): callId={}", callId);
    return response;
  }

  /**
   * 통화 종료 (Any->Peer)
   */
  public CallResponse endCall(Long callId) {
    Call call = findCall(callId);

    // 1. 상태 변경
    call.end();

    CallResponse response = CallResponse.of(call);

    // 2. 양쪽 모두에게 종료 알림 전송
    CallSignal endSignal = CallSignal.of(
        CallType.CALL_ENDED,
        callId,
        "통화가 종료되었습니다.",
        null
    );

    Long storeId = call.getStore().getStoreId();
    notificationService.sendToOwner(storeId, endSignal);
    notificationService.sendToKiosk(storeId, endSignal);

    log.info("통화 종료: callId={}", callId);
    return response;
  }

  // 5. 현재 상태 조회 (새로고침 대응)
  @Transactional(readOnly = true)
  public Optional<CallResponse> getCurrentCallStatus(Long storeId)  {
    return callRepository.findFirstByStore_StoreIdAndStatusInOrderByCreatedAtDesc(
            storeId,
            List.of(CallStatus.WAITING, CallStatus.ACTIVE)
        )
        .map(CallResponse::of);
  }

  // 통화 ID로 조회 (없으면 404 예외)
  private Call findCall(Long callId) {
    return callRepository.findById(callId)
        .orElseThrow(CallNotFoundException::new);
  }

  // 중복 요청 방지 로직 (있으면 409 예외)
  private void checkExistingCall(Long storeId) {
    callRepository.findFirstByStore_StoreIdAndStatusInOrderByCreatedAtDesc(
        storeId,
        List.of(CallStatus.WAITING, CallStatus.ACTIVE)
    ).ifPresent(c -> {
      throw new CallAlreadyExistsException();
    });
  }
}
