import styles from './MismatchModal.module.css';
import modalImage from '@/assets/KioskModal.png';

export function MismatchModal({
  isOpen,
  onClose,
  onProceedPayment,
  mismatchedProduct = [] // 배열로 변경
}) {
  if (!isOpen) return null;

  const handleOverlayClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  // 고객이 빠뜨린 경우 vs 더 담은 경우 분류
  const missedItems = [];
  const addedItems = [];

  mismatchedProduct.forEach(item => {
    const diff = Math.abs(item.customerCount - item.aiCount);
    const itemDesc = `${item.name} ${diff}개`;  // 괄호 제거

    if (item.customerCount < item.aiCount) {
      // 고객이 빠뜨림
      missedItems.push(itemDesc);
    } else {
      // 고객이 더 담음
      addedItems.push(itemDesc);
    }
  });

  // 메시지를 JSX 엘리먼트로 생성 (색상 구분)
  const messageElements = [];
  if (missedItems.length > 0) {
    messageElements.push(
      <div key="missed">
        <span className={styles.itemText}>{missedItems.join(', ')}를 </span>
        <span className={styles.missed}>빼먹지</span>
        <span className={styles.itemText}> 않으셨나요?</span>
      </div>
    );
  }
  if (addedItems.length > 0) {
    messageElements.push(
      <div key="added">
        <span className={styles.itemText}>{addedItems.join(', ')}를 더 </span>
        <span className={styles.added}>추가하지</span>
        <span className={styles.itemText}> 않으셨나요?</span>
      </div>
    );
  }

  return (
    <div className={styles.overlay} onClick={handleOverlayClick}>
      <div className={styles.modal}>
        <button className={styles.closeButton} onClick={onClose}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          </svg>
        </button>

        <img
          src={modalImage}
          alt="장바구니 불일치 안내"
          className={styles.image}
        />

        <h2 className={styles.title}>
          {messageElements.length > 0 ? messageElements : '장바구니를 확인해주세요!'}
        </h2>

        <p className={styles.subtitle}>
          상품 목록과 장바구니 다시 한번 확인해 주세요!
        </p>

        <div className={styles.buttonGroup}>
          <button
            className={styles.proceedButton}
            onClick={onProceedPayment}
          >
            결제 진행
          </button>
          <button
            className={styles.confirmButton}
            onClick={onClose}
          >
            확인하기
          </button>
        </div>
      </div>
    </div>
  );
}