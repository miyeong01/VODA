import { useState, useEffect, useMemo, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useBidirectionalCall, useBidirectionalStore } from '@/features/voice-call-bidirectional';
import { useKioskWebSocket } from '@/features/voice-call-request/api/useWebSocket';
import { useCallRequestStore } from '@/features/voice-call-request';
import { useKioskStore } from '@/features/store';
import styles from './CommunicationPage.module.css';

// API Base URL (sendBeacon용)
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

export function CommunicationPage() {
  const navigate = useNavigate();
  const { disconnect } = useBidirectionalCall();
  const { resetRequest } = useCallRequestStore();
  const { storeId } = useKioskStore();
  const effectiveStoreId = storeId || 1;
  const [showToast, setShowToast] = useState(false);
  const [elapsedTime, setElapsedTime] = useState(0);
  const waveHeights = useMemo(
    () => [...Array(40)].map(() => 20 + Math.random() * 60),
    []
  );

  // 상대방이 통화 종료했을 때 처리
  const handleRemoteCallEnded = async (notification) => {
    console.log('[CommunicationPage] 상대방이 통화 종료:', notification);
    try {
      // 백엔드 API 호출 생략 (skipApiCall = true)
      await disconnect(true);
      // 통화 요청 상태 초기화 (버튼 상태 동기화)
      resetRequest();
      console.log('[CommunicationPage] WebRTC 연결 해제 완료, 홈으로 이동');
      navigate('/');
    } catch (error) {
      console.error('[CommunicationPage] 통화 종료 처리 실패:', error);
      resetRequest();
      navigate('/');
    }
  };

  // WebSocket 연결 (통화 중에도 유지)
  useKioskWebSocket(effectiveStoreId, null, null, handleRemoteCallEnded);

  // 토스트 메시지 자동 숨김 (3초 후)
  useEffect(() => {
    const showTimer = setTimeout(() => {
      setShowToast(true);
    }, 100);
    const hideTimer = setTimeout(() => {
      setShowToast(false);
    }, 3500);

    return () => {
      clearTimeout(showTimer);
      clearTimeout(hideTimer);
    };
  }, []);

  // 통화 시간 타이머
  useEffect(() => {
    const timerInterval = setInterval(() => {
      setElapsedTime((prev) => prev + 1);
    }, 1000);

    return () => clearInterval(timerInterval);
  }, []);

  // 새로고침/페이지 이탈 시 통화 종료 API 호출 (sendBeacon)
  useEffect(() => {
    const handleBeforeUnload = () => {
      const currentCallId = useBidirectionalStore.getState().callId;
      if (currentCallId) {
        console.log('[CommunicationPage] beforeunload - sendBeacon으로 통화 종료 전송, callId:', currentCallId);
        const blob = new Blob(
          [JSON.stringify({ callId: currentCallId })],
          { type: 'application/json' }
        );
        navigator.sendBeacon(`${API_BASE_URL}/calls/end`, blob);
      }
    };

    window.addEventListener('beforeunload', handleBeforeUnload);
    return () => window.removeEventListener('beforeunload', handleBeforeUnload);
  }, []);

  // 시간 포맷팅 (MM:SS)
  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // 종료 버튼 클릭 핸들러
  const handleEndCall = async () => {
    try {
      console.log('[CommunicationPage] 통화 종료 시작');
      await disconnect();
      // 통화 요청 상태 초기화 (버튼 상태 동기화)
      resetRequest();
      console.log('[CommunicationPage] 통화 종료 완료, 홈으로 이동');
      navigate('/');
    } catch (error) {
      console.error('[CommunicationPage] 통화 종료 실패:', error);
      resetRequest();
      // 에러가 발생해도 홈으로 이동
      navigate('/');
    }
  };

  return (
    <div className={styles.container}>
      {/* 토스트 메시지 */}
      <div className={`${styles.toast} ${showToast ? styles.toastShow : styles.toastHide}`}>
        <div className={styles.toastIcon}>
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <rect width="20" height="20" rx="4" fill="#4CAF50" />
            <path
              d="M8.5 13.5L5 10L6.5 8.5L8.5 10.5L13.5 5.5L15 7L8.5 13.5Z"
              fill="white"
            />
          </svg>
        </div>
        <span className={styles.toastText}>사장님과 성공적으로 연결되었습니다!</span>
      </div>

      {/* 음성 웨이브 애니메이션 */}
      <div className={styles.waveContainer}>
        <div className={styles.waveWrapper}>
          {waveHeights.map((height, index) => (
            <div
              key={index}
              className={styles.waveBar}
              style={{
                animationDelay: `${index * 0.05}s`,
                height: `${height}%`,
              }}
            />
          ))}
        </div>
      </div>

      {/* 통화 상태 텍스트 */}
      <div className={styles.statusSection}>
        <p className={styles.statusText}>현재 사장님과 통화 중입니다.</p>
        <p className={styles.timerText}>{formatTime(elapsedTime)}</p>
      </div>

      {/* 종료 버튼 */}
      <button className={styles.endButton} onClick={handleEndCall}>
        종료
      </button>
    </div>
  );
}
