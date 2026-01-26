import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCallRequestStore } from '@/features/voice-call-request';
import { useBidirectionalCall } from '@/features/voice-call-bidirectional';
import styles from './CallButton.module.css';

export function CallButton({ disabled = false }) {
  const navigate = useNavigate();
  const { requestStatus, startRequest, resetRequest } = useCallRequestStore();
  const { connect, disconnect } = useBidirectionalCall();
  const [requestId, setRequestId] = useState(null);

  // 통화 수락됨 -> 양방향 연결
  useEffect(() => {
    if (requestStatus === 'accepted') {
      handleStartCall();
    } else if (requestStatus === 'rejected' || requestStatus === 'timeout') {
      // 거절/타임아웃 -> 3초 후 초기화
      const timer = setTimeout(() => {
        resetRequest();
      }, 3000);
      return () => clearTimeout(timer);
    }
  }, [requestStatus]);

  const handleClick = () => {
    if (disabled || requestStatus === 'requesting') return;

    // 통화 요청 시작
    const newRequestId = `call-${Date.now()}`;
    setRequestId(newRequestId);
    startRequest(newRequestId);

    // TODO: WebSocket으로 Owner에게 통화 요청 전송
    // socket.send(JSON.stringify({ type: 'CALL_REQUEST', requestId: newRequestId }));

    // 임시: 로컬 이벤트로 Owner에게 알림 (테스트용)
    window.dispatchEvent(new CustomEvent('kiosk-call-request', {
      detail: { requestId: newRequestId }
    }));

    console.log('[CallButton] 통화 요청:', newRequestId);
  };

  const handleStartCall = async () => {
    try {
      // 양방향 음성 통신 시작
      await connect('bidirectional-session-1', 'KIOSK');

      // 통화 화면으로 이동
      navigate('/communication');

      console.log('[CallButton] 양방향 통화 시작');
    } catch (error) {
      console.error('[CallButton] 통화 시작 실패:', error);
      resetRequest();
    }
  };

  const getButtonText = () => {
    switch (requestStatus) {
      case 'requesting':
        return '연결 대기 중...';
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
      disabled={disabled || requestStatus !== 'idle'}
    >
      {getButtonText()}
    </button>
  );
}
