import { useEffect, useState } from 'react';
import styles from './ConnectingModal.module.css';

export function ConnectingModal({ isOpen, onTimeout, timeoutSeconds = 20 }) {
  const [remainingTime, setRemainingTime] = useState(timeoutSeconds);

  useEffect(() => {
    if (!isOpen) {
      setRemainingTime(timeoutSeconds);
      return;
    }

    // 카운트다운
    const interval = setInterval(() => {
      setRemainingTime((prev) => {
        if (prev <= 1) {
          clearInterval(interval);
          onTimeout?.();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [isOpen, timeoutSeconds, onTimeout]);

  if (!isOpen) return null;

  return (
    <div className={styles.overlay}>
      <div className={styles.modal}>
        <div className={styles.spinnerWrapper}>
          <div className={styles.spinner}></div>
        </div>

        <h2 className={styles.title}>점주에게 연결 중...</h2>

        <p className={styles.subtitle}>
          잠시만 기다려주세요. 점주가 응답하면 통화가 시작됩니다.
        </p>

        <div className={styles.timer}>
          <span className={styles.timerText}>{remainingTime}초</span>
        </div>
      </div>
    </div>
  );
}
