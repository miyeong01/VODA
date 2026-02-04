import { useEffect, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import KioskComplete from '@/assets/KioskComplete.png';
import { endPayment } from '@/features/payment/api/endPayment';
import styles from './PaymentCompletePage.module.css';

export function PaymentCompletePage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [countdown, setCountdown] = useState(5);

  // 결제 완료 페이지 (endPayment는 ProductScanPage에서 이미 호출됨)
  useEffect(() => {
    // localStorage 정리 (새로운 결제를 위해)
    localStorage.removeItem('currentAnalysisSessionId');
  }, []);


  useEffect(() => {
    if (countdown <= 0) {
      navigate('/');
      return;
    }

    const timer = setTimeout(() => {
      setCountdown(countdown - 1);
    }, 1000);

    return () => clearTimeout(timer);
  }, [countdown, navigate]);


  return (
    <div className={styles.container}>
      <div className={styles.content}>
        <img
          src={KioskComplete}
          alt="결제 완료"
          className={styles.image}
        />

        <h1 className={styles.title}>이용해 주셔서 감사합니다</h1>

        <p className={styles.subtitle}>
          잊은 물건 없는지 다시 한번 확인해주세요!
        </p>

        <p className={styles.countdown}>
          {countdown}초 후 다음화면으로 이동합니다.
        </p>
      </div>
    </div>
  );
}
