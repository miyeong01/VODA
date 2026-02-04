import { useState } from 'react';
import styles from './AppealModal.module.css';
import { reportError } from './api/reportError';

export function AppealModal({ isOpen, onClose, eventId }) {
  const [isChecked, setIsChecked] = useState(false);
  const [explanation, setExplanation] = useState('');
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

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

  const handleSubmit = async () => {
    console.log('[AppealModal] 제출 시도 - eventId:', eventId, 'isChecked:', isChecked);

    if (!isChecked) return;

    if (!eventId) {
      console.warn('[AppealModal] eventId가 없습니다. THEFT 알림이 먼저 와야 합니다.');
      alert('감지된 이벤트가 없습니다. 도난 감지 알림이 온 후에 신고할 수 있습니다.');
      return;
    }

    setIsLoading(true);
    try {
      await reportError({
        eventId,
        errorCheck: isChecked,
        errorComment: explanation,
      });
      setIsSubmitted(true);
    } catch (error) {
      console.error('오류신고 실패:', error);
      alert('오류신고 전송에 실패했습니다. 다시 시도해주세요.');
    } finally {
      setIsLoading(false);
    }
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
          <h2 className={styles.title}>전송이 완료되었습니다</h2>
          <p className={styles.completeMessage}>
            전달해주신 내용은 영상과 함께 사장님이 직접 확인할 예정입니다.
            <br /><br />
            지금 바로 안심하고 귀가하시거나 이용을 계속하셔도 좋습니다.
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

        <h2 className={styles.title}>이용에 불편을 드려 죄송합니다.</h2>

        <p className={styles.description}>
          매장 이용 중 오해가 발생했나요?
          <br /><br />
          현재 사장님 부재로 연결이 어렵습니다.
          <br /><br />
          아래 내용을 작성해 주시면 사장님이 나중에 영상을 통해 확인하실 수 있습니다.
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
          placeholder="예: 물건을 고르다 잠시 내려놓았습니다 / 가방에서 개인 소지품을 꺼냈습니다"
          value={explanation}
          onChange={(e) => setExplanation(e.target.value)}
          rows={4}
        />

        <button
          className={`${styles.submitButton} ${!isChecked || isLoading ? styles.disabled : ''}`}
          onClick={handleSubmit}
          disabled={!isChecked || isLoading}
        >
          {isLoading ? '전송 중...' : '제출하기'}
        </button>
      </div>
    </div>
  );
}