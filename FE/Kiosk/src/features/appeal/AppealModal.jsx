import { useState } from 'react';
import styles from './AppealModal.module.css';

export function AppealModal({ isOpen, onClose }) {
  const [isChecked, setIsChecked] = useState(false);
  const [explanation, setExplanation] = useState('');
  const [isSubmitted, setIsSubmitted] = useState(false);

  if (!isOpen) return null;

  const handleOverlayClick = (e) => {
    if (e.target === e.currentTarget) {
      handleClose();
    }
  };

  const handleClose = () => {
    setIsChecked(false);
    setExplanation('');
    setIsSubmitted(false);
    onClose();
  };

  const handleSubmit = () => {
    if (!isChecked) return;
    // TODO: API 연동
    setIsSubmitted(true);
  };

  // 제출 완료 화면
  if (isSubmitted) {
    return (
      <div className={styles.overlay} onClick={handleOverlayClick}>
        <div className={styles.modal}>
          <button className={styles.closeButton} onClick={handleClose}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            </svg>
          </button>

          <div className={styles.completeIcon}>✓</div>
          <h2 className={styles.title}>소명이 완료되었습니다</h2>
          <p className={styles.completeMessage}>
            남겨주신 설명과 당시 영상이 사장님께 안전하게 전달되었습니다.
            <br /><br />
            사장님이 확인 후 오해를 풀 예정이니, 안심하고 이용을 계속하시거나 귀가하셔도 좋습니다.
            <br /><br />
            감사합니다.
          </p>
          <button className={styles.confirmButton} onClick={handleClose}>
            확인
          </button>
        </div>
      </div>
    );
  }

  // 소명 입력 화면
  return (
    <div className={styles.overlay} onClick={handleOverlayClick}>
      <div className={styles.modal}>
        <button className={styles.closeButton} onClick={handleClose}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
          </svg>
        </button>

        <h2 className={styles.title}>상황 설명</h2>

        <p className={styles.description}>
          현재 시스템이 이용자님의 행동을 이상 징후로 감지했습니다.
          <br /><br />
          사장님과 연결이 되지 않아, 대신 상황 설명을 남겨주시면 녹화된 영상과 함께 사장님께 즉시 전달되어 오해를 풀 수 있습니다.
        </p>

        <label className={styles.checkboxLabel}>
          <input
            type="checkbox"
            checked={isChecked}
            onChange={(e) => setIsChecked(e.target.checked)}
            className={styles.checkbox}
          />
          <span className={styles.checkboxText}>
            정상적으로 매장을 이용 중이며, 어떠한 부정 행위도 하지 않았습니다.
          </span>
        </label>

        <textarea
          className={styles.textarea}
          placeholder="사장님이 영상을 확인하실 때 참고할 수 있도록 당시 상황을 적어주세요. (예: 물건을 고르다 잠시 내려놓았습니다 / 가방에서 개인 소지품을 꺼냈습니다)"
          value={explanation}
          onChange={(e) => setExplanation(e.target.value)}
          rows={4}
        />

        <button
          className={`${styles.submitButton} ${!isChecked ? styles.disabled : ''}`}
          onClick={handleSubmit}
          disabled={!isChecked}
        >
          제출하기
        </button>
      </div>
    </div>
  );
}