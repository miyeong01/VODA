import styles from './CallConfirmModal.module.css';

export function CallConfirmModal({ isOpen, onClose, onConfirm, onReject }) {
  if (!isOpen) return null;

  const handleOverlayClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div className={styles.overlay} onClick={handleOverlayClick}>
      <div className={styles.modal}>
        <button className={styles.closeButton} onClick={onClose}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
          </svg>
        </button>

        <div className={styles.iconWrapper}>
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>
          </svg>
        </div>

        <h2 className={styles.title}>점주에게 통화를 요청하시겠습니까?</h2>

        <p className={styles.subtitle}>
          상황을 직접 설명하고 싶으시면 통화 요청을 해주세요.
        </p>

        <div className={styles.buttonGroup}>
          <button className={styles.confirmButton} onClick={onConfirm}>
            예
          </button>
          <button className={styles.rejectButton} onClick={onReject}>
            아니오
          </button>
        </div>
      </div>
    </div>
  );
}
