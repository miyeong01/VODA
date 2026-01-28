import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import KioskLogo from '@/assets/KioskLogo.png';
import KioskMain from '@/assets/KioskMain.png';
import { CallButton } from '@/widgets/call-button';
import { PaymentStartModal } from '@/features/payment-start';
// TODO: 백엔드 API 연동 완료 후 주석 해제
// import { startAnalysis } from '@/features/payment-start/api/startAnalysis';
import styles from './KioskMainPage.module.css';

export function KioskMainPage() {
  const navigate = useNavigate();
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleSelfCheckout = () => {
    setIsModalOpen(true);
  };

  // TODO: 백엔드 API 연동 완료 후 아래 주석 해제하고 임시 코드 삭제
  // const handleModalConfirm = async () => {
  //   try {
  //     await startAnalysis(1);
  //     setIsModalOpen(false);
  //     navigate('/product-scan');
  //   } catch (error) {
  //     console.error('분석 시작 실패:', error);
  //   }
  // };

  // 임시 코드: API 없이 바로 페이지 이동
  const handleModalConfirm = () => {
    setIsModalOpen(false);
    navigate('/product-scan');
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
          <CallButton
            // TODO: 방해금지 모드일 때 disabled={isDoNotDisturbMode}
          />
          <div className={styles.speechBubble}>
            {/* TODO: 방해금지 모드일 때 멘트 변경 */}
            <span>버튼을 누르면 사장님과 연결됩니다.</span>
          </div>
        </div>
      </div>

      <PaymentStartModal
        isOpen={isModalOpen}
        onClose={handleModalClose}
        onConfirm={handleModalConfirm}
      />
    </div>
  );
}
