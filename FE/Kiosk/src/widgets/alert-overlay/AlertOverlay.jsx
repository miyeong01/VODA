import { useAlertStore } from '@/features/store';
import styles from './AlertOverlay.module.css';

export function AlertOverlay() {
  const { isAlertVisible, alertType, alertMessage, hideAlert } = useAlertStore();

  // THEFT는 메인페이지에서 오류신고 버튼으로 처리하므로 오버레이 표시 안함
  if (!isAlertVisible || alertType === 'THEFT') return null;

  const defaultMessages = {
    THEFT: '도난이 의심됩니다. 확인해주세요.',
    MISMATCH: '결제 불일치가 감지되었습니다.',
  };

  const displayMessage = alertMessage || defaultMessages[alertType] || defaultMessages.THEFT;

  return (
    <div className={styles.overlay} onClick={hideAlert}>
      <div className={styles.content}>
        <div className={styles.icon}>
          <span className={styles.exclamation}>!</span>
        </div>
        <p className={styles.message}>{displayMessage}</p>
        <button className={styles.button} onClick={hideAlert}>
          확인
        </button>
      </div>
    </div>
  );
}
