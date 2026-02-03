import styles from './BackConfirmModal.module.css';

export function BackConfirmModal({ isOpen, onClose, onConfirm }) {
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
                        <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                    </svg>
                </button>

                <h2 className={styles.title}>정말 뒤로 가시겠습니까?</h2>

                <p className={styles.subtitle}>
                    장바구니의 모든 상품이 삭제됩니다
                </p>

                <div className={styles.buttonGroup}>
                    <button className={styles.cancelButton} onClick={onClose}>
                        취소
                    </button>
                    <button className={styles.confirmButton} onClick={onConfirm}>
                        확인
                    </button>
                </div>
            </div>
        </div>
    );
}
