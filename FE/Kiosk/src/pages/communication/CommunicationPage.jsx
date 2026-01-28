import { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { useBidirectionalCall } from '@/features/voice-call-bidirectional';
import styles from './CommunicationPage.module.css';

export function CommunicationPage() {
  const navigate = useNavigate();
  const { disconnect } = useBidirectionalCall();
  const [showToast, setShowToast] = useState(false);
  const [elapsedTime, setElapsedTime] = useState(0);
  const waveHeights = useMemo(
    () => [...Array(40)].map(() => 20 + Math.random() * 60),
    []
  );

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
      console.log('[CommunicationPage] 통화 종료 완료, 홈으로 이동');
      navigate('/');
    } catch (error) {
      console.error('[CommunicationPage] 통화 종료 실패:', error);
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
