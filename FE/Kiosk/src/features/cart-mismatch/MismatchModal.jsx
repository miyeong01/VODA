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

  // 메시지 생성
  const messages = [];
  if (missedItems.length > 0) {
    messages.push(`${missedItems.join(', ')}를 빼먹지 않으셨나요?`);
  }
  if (addedItems.length > 0) {
    messages.push(`${addedItems.join(', ')}를 더 추가하지 않으셨나요?`);
  }

  const displayMessage = messages.join('\n');  // 줄바꿈 추가

  return (
    <div className={styles.overlay} onClick={handleOverlayClick}>
      <div className={styles.modal}>
        <img
          src={modalImage}
          alt="장바구니 불일치 안내"
          className={styles.image}
        />

        <h2 className={styles.title}>
          {displayMessage || '장바구니를 확인해주세요!'}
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