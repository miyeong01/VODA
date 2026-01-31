import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import KioskLogo from '@/assets/KioskLogo.png';
import KioskMain from '@/assets/KioskMain.png';
import { PaymentStartModal } from '@/features/payment-start';
import { AppealModal } from '@/features/appeal';
import { startAnalysis } from '@/features/payment-start/api/startAnalysis';
import styles from './KioskMainPage.module.css';

export function KioskMainPage() {
  const navigate = useNavigate();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isAppealModalOpen, setIsAppealModalOpen] = useState(false);

  const handleSelfCheckout = () => {
    setIsModalOpen(true);
  };

  const handleModalConfirm = async () => {
    try {
      const response = await startAnalysis(1);
      const { analysisSessionId } = response.data;
      setIsModalOpen(false);
      navigate('/product-scan', { state: { analysisSessionId } });
    } catch (error) {
      console.error('분석 시작 실패:', error);
    }
  };

  const handleModalClose = () => {
    setIsModalOpen(false);
  };

  // TODO: 방해금지 모드 상태 관리 (나중에 구현)
  // const [isDoNotDisturbMode, setIsDoNotDisturbMode] = useState(false);

  return (
    <div className={styles.container}>
      <div className={styles.logoSection}>
        <img src={KioskLogo} alt="경수네 아이스크림" className={styles.logo} />
      </div>

      <div className={styles.guideSection}>
        <img src={KioskMain} alt="이용 안내" className={styles.guideImage} />
      </div>

      <div className={styles.buttonSection}>
        <button className={styles.selfCheckoutButton} onClick={handleSelfCheckout}>
          셀프 결제
        </button>

        <div className={styles.helpRow}>
          <button
            className={styles.appealButton}
            onClick={() => setIsAppealModalOpen(true)}
          >
            오류 신고
          </button>
          <div className={styles.speechBubble}>
            <span>이상 징후 감지 시 상황을 설명할 수 있습니다.</span>
          </div>
        </div>
      </div>

      <PaymentStartModal
        isOpen={isModalOpen}
        onClose={handleModalClose}
        onConfirm={handleModalConfirm}
      />

      <AppealModal
        isOpen={isAppealModalOpen}
        onClose={() => setIsAppealModalOpen(false)}
      />
    </div>
  );
}
