import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import KioskLogo from '@/assets/KioskLogo.png';
import KioskMain from '@/assets/KioskMain.png';
import { PaymentStartModal } from '@/features/payment-start';
import { AppealModal, CallConfirmModal, ConnectingModal } from '@/features/appeal';
import { startAnalysis } from '@/features/payment-start/api/startAnalysis';
import { useKioskStore, useAlertStore } from '@/features/store';
import { useKioskWebSocket } from '@/features/voice-call-request/api/useWebSocket';
import { useCallRequestStore } from '@/features/voice-call-request';
import { useBidirectionalCall } from '@/features/voice-call-bidirectional';
import { requestCall } from '@/features/voice-call-request/api/callRequest';
import styles from './KioskMainPage.module.css';

export function KioskMainPage() {
  const navigate = useNavigate();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isAppealModalOpen, setIsAppealModalOpen] = useState(false);
  const [isCallConfirmModalOpen, setIsCallConfirmModalOpen] = useState(false);
  const [isConnectingModalOpen, setIsConnectingModalOpen] = useState(false);
  const [callSessionId, setCallSessionId] = useState(null);

  // 점포 설정 가져오기 (없으면 기본값 1 사용)
  const { storeId } = useKioskStore();
  const {
    eventId,
    isAlertVisible,
    showAlert,
    hideAlert,
    extendAlertTimer,
    enableCustomerCall,
    callStartTime,
    callEndTime
  } = useAlertStore();
  const effectiveStoreId = storeId || 1;

  // 통화 요청 관련
  const { requestStatus, startRequest, acceptRequest, rejectRequest, timeoutRequest, resetRequest } = useCallRequestStore();
  const { connect } = useBidirectionalCall();

  // 현재 시간이 호출 가능 시간대인지 체크
  const isWithinCallTime = () => {
    // 🔧 테스트용: 시간대 체크 비활성화 (항상 true 반환)
    if (!enableCustomerCall) {
      return false;
    }

    return true;

    /* 원본 코드 (테스트 후 복원용)
    const now = new Date();
    const currentTime = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

    console.log('┌─────────────────────────────────────────────────┐');
    console.log('│          [KioskMainPage] 통화 가능 여부 체크          │');
    console.log('├─────────────────────────────────────────────────┤');
    console.log(`│ 현재 시간: ${currentTime}`);
    console.log(`│ enableCustomerCall: ${enableCustomerCall}`);
    console.log(`│ callStartTime: ${callStartTime}`);
    console.log(`│ callEndTime: ${callEndTime}`);
    console.log('├─────────────────────────────────────────────────┤');

    if (!enableCustomerCall) {
      console.log('│ ❌ 결과: 고객호출 비활성화 → AppealModal');
      console.log('└─────────────────────────────────────────────────┘');
      return false;
    }

    if (!callStartTime || !callEndTime) {
      console.log('│ ❌ 결과: 시간 설정 없음 → AppealModal');
      console.log('└─────────────────────────────────────────────────┘');
      return false;
    }

    // callStartTime, callEndTime은 "HH:mm:ss" 또는 "HH:mm" 형식
    const start = callStartTime.substring(0, 5);
    const end = callEndTime.substring(0, 5);

    const isWithin = currentTime >= start && currentTime <= end;

    if (isWithin) {
      console.log(`│ ✅ 결과: 시간대 내 (${start} ~ ${end}) → CallConfirmModal`);
    } else {
      console.log(`│ ❌ 결과: 시간대 밖 (${start} ~ ${end}) → AppealModal`);
    }
    console.log('└─────────────────────────────────────────────────┘');

    return isWithin;
    */
  };

  // 오류신고 버튼 클릭 핸들러
  const handleAppealClick = () => {
    // 절도 알림이 활성화된 경우 먼저 숨김
    if (isAlertVisible) {
      hideAlert();
    }

    // 오류신고 프로세스 진입 시 타이머 연장
    extendAlertTimer();

    if (isWithinCallTime()) {
      // 고객호출 활성화 & 시간대 내 → 통화 확인 모달 표시
      setIsCallConfirmModalOpen(true);
    } else {
      // 그 외 → 바로 AppealModal 표시
      setIsAppealModalOpen(true);
    }
  };

  // 통화 요청 확인 (예)
  const handleCallConfirm = async () => {
    // 절도 알림이 활성화된 경우 먼저 숨김
    if (isAlertVisible) {
      hideAlert();
    }
    // 통화 요청 진행 시 타이머 연장
    extendAlertTimer();

    setIsCallConfirmModalOpen(false);
    setIsConnectingModalOpen(true);

    try {
      startRequest();
      const kioskId = import.meta.env.VITE_KIOSK_ID || 'KIOSK_001';

      const response = await requestCall({
        storeId: effectiveStoreId,
        kioskId,
        reason: '오류 신고 - 통화 요청',
      });

      console.log('[KioskMainPage] 통화 요청 응답:', response);
      setCallSessionId(response.sessionId);
    } catch (error) {
      console.error('[KioskMainPage] 통화 요청 실패:', error);
      setIsConnectingModalOpen(false);
      resetRequest();
      alert('통화 요청에 실패했습니다. 오류 신고로 전환합니다.');
      setIsAppealModalOpen(true);
    }
  };

  // 연결 타임아웃 (20초)
  const handleConnectingTimeout = () => {
    console.log('[KioskMainPage] 연결 타임아웃');
    // 타임아웃 후 AppealModal로 전환 시 타이머 연장
    extendAlertTimer();

    setIsConnectingModalOpen(false);
    resetRequest();
    setIsAppealModalOpen(true);
  };

  // 통화 요청 거절 (아니오)
  const handleCallReject = () => {
    // 통화 거절 후 AppealModal로 전환 시 타이머 연장
    extendAlertTimer();

    setIsCallConfirmModalOpen(false);
    setIsAppealModalOpen(true);
  };

  // WebSocket 콜백 - 통화 수락
  const handleCallAccepted = async (notification) => {
    console.log('[KioskMainPage] 통화 수락됨:', notification);
    setIsConnectingModalOpen(false);
    const receivedSessionId = notification.data?.sessionId || notification.sessionId || callSessionId;

    acceptRequest();

    try {
      await connect(receivedSessionId, 'KIOSK', notification.callId);
      navigate('/communication');
    } catch (error) {
      console.error('[KioskMainPage] 통화 연결 실패:', error);
      resetRequest();
      setIsAppealModalOpen(true);
    }
  };

  // WebSocket 콜백 - 통화 거절
  const handleCallRejected = (notification) => {
    console.log('[KioskMainPage] 통화 거절됨:', notification);
    setIsConnectingModalOpen(false);
    if (notification.reason === 'TIMEOUT') {
      timeoutRequest();
    } else {
      rejectRequest();
    }
    // 통화 거절 시 AppealModal로 전환
    setTimeout(() => {
      resetRequest();
      setIsAppealModalOpen(true);
    }, 2000);
  };

  // THEFT 알림 핸들러
  const handleNotification = async (notification) => {
    if (notification.type === 'THEFT') {
      console.log('[KioskMainPage] 🚨 절도 감지!', notification);

      try {
        // 1. beep 효과음 재생
        const beepSound = new Audio('/sounds/alert-beep.mp3');
        beepSound.volume = 0.5;
        await beepSound.play();

        // beep이 끝날 때까지 대기 (최대 3초 타임아웃)
        await new Promise((resolve) => {
          beepSound.onended = resolve;
          beepSound.onerror = () => {
            console.error('[KioskMainPage] beep 재생 중 오류');
            resolve(); // 오류 시에도 TTS 진행
          };
          // 타임아웃 설정 (최대 3초)
          setTimeout(resolve, 3000);
        });

        // 2. TTS 재생 (beep 완료 후 확실히 실행)
        if (notification.voiceUrl) {
          const ttsAudio = new Audio(notification.voiceUrl);
          ttsAudio.volume = 0.8;
          await ttsAudio.play();
          console.log('[KioskMainPage] ✅ TTS 재생 시작:', notification.voiceUrl);
        } else {
          console.warn('[KioskMainPage] ⚠️ voiceUrl이 없어 TTS 재생 불가');
        }
      } catch (err) {
        console.error('[KioskMainPage] 오디오 재생 실패:', err);

        // beep 실패해도 TTS는 시도
        if (notification.voiceUrl) {
          try {
            const ttsAudio = new Audio(notification.voiceUrl);
            ttsAudio.volume = 0.8;
            await ttsAudio.play();
            console.log('[KioskMainPage] ✅ TTS 재생 시작 (beep 스킵):', notification.voiceUrl);
          } catch (ttsErr) {
            console.error('[KioskMainPage] TTS 재생 실패:', ttsErr);
          }
        }
      }

      // 3. 알림 UI 표시
      showAlert(notification);
    }
  };

  // WebSocket 연결
  useKioskWebSocket(effectiveStoreId, handleCallAccepted, handleCallRejected, null, handleNotification);

  // 통화 요청 상태 변화 감지
  useEffect(() => {
    if (requestStatus === 'rejected' || requestStatus === 'timeout') {
      setIsConnectingModalOpen(false);
      const timer = setTimeout(() => {
        resetRequest();
        setIsAppealModalOpen(true);
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [requestStatus, resetRequest]);

  const handleSelfCheckout = () => {
    if (isAlertVisible) {
      hideAlert();
    }
    setIsModalOpen(true);
  };

  const handleModalConfirm = async () => {
    try {
      const response = await startAnalysis(effectiveStoreId);
      const { analysisSessionId, storeSessionId } = response;
      setIsModalOpen(false);
      navigate('/product-scan', { state: { analysisSessionId, storeSessionId } });
    } catch (error) {
      console.error('분석 시작 실패:', error);
    }
  };

  const handleModalClose = () => {
    setIsModalOpen(false);
  };

  // TODO: 방해금지 모드 상태 관리 (나중에 구현)
  // const [isDoNotDisturbMode, setIsDoNotDisturbMode] = useState(false);


  const handleContainerClick = (e) => {
    // 버튼이 아닌 영역 클릭 시 경고 닫기
    if (isAlertVisible) {
      const clickedElement = e.target;
      // 버튼이나 버튼 내부 요소를 클릭하지 않은 경우에만 경고 닫기
      if (!clickedElement.closest('button')) {
        hideAlert();
      }
    }
  };

  return (
    <div
      className={`${styles.container} ${isAlertVisible ? styles.alertActive : ''}`}
      onClick={handleContainerClick}
    >
      {/* 절도 알림 메시지 */}
      {isAlertVisible && (
        <div className={styles.alertMessage}>
          🚨 고객님, 상품 확인이 필요합니다.
        </div>
      )}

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

        {/* THEFT 알림 시에만 오류신고 버튼 표시 (1분간 유지) */}
        {isAlertVisible && (
          <div className={styles.helpRow}>
            <button
              className={styles.appealButton}
              onClick={handleAppealClick}
              disabled={requestStatus === 'requesting'}
            >
              {requestStatus === 'requesting' ? '연결 대기 중...' : '오류 신고'}
            </button>
            <div className={styles.speechBubble}>
              <span>이상 징후 감지 시 상황을 설명할 수 있습니다.</span>
            </div>
          </div>
        )}
      </div>

      <PaymentStartModal
        isOpen={isModalOpen}
        onClose={handleModalClose}
        onConfirm={handleModalConfirm}
      />

      <AppealModal
        isOpen={isAppealModalOpen}
        onClose={() => {
          setIsAppealModalOpen(false);
          // 오류신고 프로세스 종료 시 알림 상태 초기화
          hideAlert();
        }}
        eventId={eventId}
      />

      <CallConfirmModal
        isOpen={isCallConfirmModalOpen}
        onClose={() => setIsCallConfirmModalOpen(false)}
        onConfirm={handleCallConfirm}
        onReject={handleCallReject}
      />

      <ConnectingModal
        isOpen={isConnectingModalOpen}
        onTimeout={handleConnectingTimeout}
        timeoutSeconds={20}
      />
    </div>
  );
}
