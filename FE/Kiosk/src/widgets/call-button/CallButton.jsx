import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCallRequestStore } from '@/features/voice-call-request';
import { useBidirectionalCall } from '@/features/voice-call-bidirectional';
import { useKioskWebSocket } from '@/features/voice-call-request/api/useWebSocket';
import { requestCall, endCall } from '@/features/voice-call-request/api/callRequest';
import { useKioskStore, useAlertStore } from '@/features/store';
import styles from './CallButton.module.css';

export function CallButton({ disabled = false }) {
  const navigate = useNavigate();
  const { requestStatus, startRequest, acceptRequest, rejectRequest, timeoutRequest, resetRequest } = useCallRequestStore();
  const { connect, disconnect } = useBidirectionalCall();
  const { storeId } = useKioskStore();
  const { showAlert } = useAlertStore();
  const effectiveStoreId = storeId || 1; // 기본값 1
  const [callId, setCallId] = useState(null);
  const [sessionId, setSessionId] = useState(null);

  // WebSocket 알림 핸들러
  const handleCallAccepted = (notification) => {
    console.log('[CallButton] 🔔 통화 수락됨!');
    console.log('[CallButton] 📋 전체 notification:', JSON.stringify(notification, null, 2));
    console.log('[CallButton] 📋 notification.data:', notification.data);
    console.log('[CallButton] 🆔 notification.sessionId:', notification.sessionId);
    console.log('[CallButton] 🆔 notification.data?.sessionId:', notification.data?.sessionId);

    const receivedSessionId = notification.data?.sessionId || notification.sessionId || notification.callId;
    console.log('[CallButton] ✅ 최종 sessionId:', receivedSessionId);

    if (!receivedSessionId) {
      console.error('[CallButton] ❌ sessionId를 받지 못했습니다!');
      alert('세션 정보를 받지 못했습니다. 다시 시도해주세요.');
      resetRequest();
      return;
    }

    setSessionId(receivedSessionId);
    acceptRequest();
  };

  const handleCallRejected = (notification) => {
    console.log('[CallButton] 통화 거절됨:', notification);
    if (notification.reason === 'TIMEOUT') {
      timeoutRequest();
    } else {
      rejectRequest();
    }
  };

  const handleCallEnded = async (notification) => {
    console.log('[CallButton] 통화 종료됨:', notification);
    try {
      console.log('[CallButton] 상대방이 통화 종료, WebRTC 연결 해제');
      // 백엔드 API 호출 생략 (skipApiCall = true)
      await disconnect(true);
      resetRequest();
      setCallId(null);
      setSessionId(null);
    } catch (error) {
      console.error('[CallButton] 통화 종료 처리 실패:', error);
      resetRequest();
    }
  };

  const handleNotification = (notification) => {
    if (notification.type === 'THEFT') {
      console.log('[CallButton] 🚨 절도 감지!', notification);
      showAlert(notification);
    }
  };

  // WebSocket 연결
  useKioskWebSocket(effectiveStoreId, handleCallAccepted, handleCallRejected, handleCallEnded, handleNotification);

  // 통화 수락됨 -> 양방향 연결
  useEffect(() => {
    console.log('[CallButton] useEffect - requestStatus:', requestStatus, 'sessionId:', sessionId);
    if (requestStatus === 'accepted' && sessionId) {
      console.log('[CallButton] 조건 충족 - 통화 시작 호출');
      handleStartCall();
    } else if (requestStatus === 'rejected' || requestStatus === 'timeout') {
      // 거절/타임아웃 -> 3초 후 초기화
      const timer = setTimeout(() => {
        resetRequest();
      }, 3000);
      return () => clearTimeout(timer);
    }
  }, [requestStatus, sessionId]);

  const handleClick = async () => {
    if (disabled) return;

    // 🆕 통화 요청 중일 때는 취소 처리
    if (requestStatus === 'requesting') {
      await handleCancelRequest();
      return;
    }

    // 통화 요청이 아닌 다른 상태에서는 클릭 불가
    if (requestStatus !== 'idle') return;

    try {
      // 통화 요청 상태로 변경
      startRequest();

      // 서버로 통화 요청 전송
      const kioskId = import.meta.env.VITE_KIOSK_ID || 'KIOSK_001';

      const response = await requestCall({
        storeId: effectiveStoreId,
        kioskId,
        reason: '고객 지원 요청',
      });

      console.log('[CallButton] 📡 통화 요청 응답:', response);
      console.log('[CallButton] 🆔 받은 callId:', response.callId);
      console.log('[CallButton] 🆔 받은 sessionId:', response.sessionId);

      setCallId(response.callId);
      setSessionId(response.sessionId);

      console.log('[CallButton] 통화 요청 전송 완료');
    } catch (error) {
      console.error('[CallButton] 통화 요청 실패:', error);
      resetRequest();
      alert('통화 요청에 실패했습니다. 다시 시도해주세요.');
    }
  };

  // 🆕 통화 요청 취소 처리
  const handleCancelRequest = async () => {
    if (!callId) {
      console.warn('[CallButton] callId가 없어 취소할 수 없습니다.');
      resetRequest();
      return;
    }

    try {
      console.log('[CallButton] 통화 요청 취소:', callId);
      await endCall(callId);
      resetRequest();
      setCallId(null);
      setSessionId(null);
    } catch (error) {
      console.error('[CallButton] 통화 취소 실패:', error);
      resetRequest();
    }
  };

  const handleStartCall = async () => {
    try {
      console.log('[CallButton] handleStartCall 시작');
      console.log('[CallButton] ✅ 사용할 sessionId:', sessionId);
      console.log('[CallButton] ✅ 사용할 callId:', callId);

      // ⭐ sessionId validation
      if (!sessionId) {
        console.error('[CallButton] ❌ sessionId가 없습니다!');
        alert('세션 ID가 없어 통화를 시작할 수 없습니다. 다시 시도해주세요.');
        resetRequest();
        return;
      }

      // 양방향 음성 통신 시작
      console.log('[CallButton] connect() 호출 중... sessionId:', sessionId, 'role: KIOSK, callId:', callId);
      await connect(sessionId, 'KIOSK', callId);
      console.log('[CallButton] ✅ connect() 완료');

      // 통화 화면으로 이동
      console.log('[CallButton] navigate("/communication") 호출');
      navigate('/communication');

      console.log('[CallButton] ✅ 양방향 통화 시작 완료');
    } catch (error) {
      console.error('[CallButton] ❌ 통화 시작 실패:', error);
      alert('통화 연결에 실패했습니다: ' + (error.message || '알 수 없는 오류'));
      resetRequest();
    }
  };

  const getButtonText = () => {
    switch (requestStatus) {
      case 'requesting':
        return '취소'; // 🆕 "연결 대기 중..." → "취소"로 변경
      case 'accepted':
        return '연결 중...';
      case 'rejected':
        return '통화 거절됨';
      case 'timeout':
        return '응답 없음';
      default:
        return '도움 요청';
    }
  };

  const getButtonClass = () => {
    let className = styles.callButton;
    if (disabled) className += ` ${styles.disabled}`;
    if (requestStatus === 'requesting') className += ` ${styles.requesting}`;
    if (requestStatus === 'rejected' || requestStatus === 'timeout') className += ` ${styles.failed}`;
    return className;
  };

  return (
    <button
      className={getButtonClass()}
      onClick={handleClick}
      disabled={disabled || (requestStatus !== 'idle' && requestStatus !== 'requesting')}
    >
      {getButtonText()}
    </button>
  );
}
