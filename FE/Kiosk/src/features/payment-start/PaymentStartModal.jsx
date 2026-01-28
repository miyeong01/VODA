import styles from './PaymentStartModal.module.css';
import modalImage from '@/assets/KioskModal.png';

export function PaymentStartModal({ isOpen, onClose, onConfirm }) {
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

        <img
          src={modalImage}
          alt="상품 인식 안내"
          className={styles.image}
        />

        <h2 className={styles.title}>상품 인식을 시작하시겠습니까?</h2>

        <p className={styles.subtitle}>
          상품을 겹치지 않고 상품명이 보이게 올려주세요
        </p>

        <button className={styles.confirmButton} onClick={onConfirm}>
          확인
        </button>
      </div>
    </div>
  );
}