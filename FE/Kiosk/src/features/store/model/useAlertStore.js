import { create } from 'zustand';

// 타이머 ID (store 외부에서 관리)
let alertTimerId = null;

// 타이머 지속 시간 (1분 = 60초)
const ALERT_DURATION = 60 * 1000;

export const useAlertStore = create((set, get) => ({
  // 경고 상태
  isAlertVisible: false,
  alertType: null, // 'THEFT', 'MISMATCH' 등
  alertMessage: null,
  voiceUrl: null,
  eventId: null, // 오류신고용 이벤트 ID

  // 고객호출 설정 (THEFT 알림 시 수신)
  enableCustomerCall: false,
  callStartTime: null, // "HH:mm" 형식
  callEndTime: null,

  // 경고 표시
  showAlert: (notification) => {
    // 기존 타이머가 있으면 클리어
    if (alertTimerId) {
      clearTimeout(alertTimerId);
      alertTimerId = null;
    }

    set({
      isAlertVisible: true,
      alertType: notification.type,
      alertMessage: notification.message,
      voiceUrl: notification.voiceUrl || null,
      eventId: notification.eventId || null,
      // 고객호출 설정 저장
      enableCustomerCall: notification.enableCustomerCall || false,
      callStartTime: notification.callStartTime || null,
      callEndTime: notification.callEndTime || null,
    });

    // 음성 재생
    if (notification.voiceUrl) {
      try {
        const audio = new Audio(notification.voiceUrl);
        audio.play().catch((e) => console.error('음성 재생 실패:', e));
      } catch (error) {
        console.error('Audio 객체 생성 실패:', error);
      }
    }

    // 1분 후 자동으로 경고 숨기기
    alertTimerId = setTimeout(() => {
      console.log('[useAlertStore] 1분 경과, 경고 자동 숨김');
      get().hideAlert();
    }, ALERT_DURATION);
  },

  // 경고 숨기기
  hideAlert: () => {
    // 타이머 클리어
    if (alertTimerId) {
      clearTimeout(alertTimerId);
      alertTimerId = null;
    }

    set({
      isAlertVisible: false,
      alertType: null,
      alertMessage: null,
      voiceUrl: null,
      eventId: null,
      enableCustomerCall: false,
      callStartTime: null,
      callEndTime: null,
    });
  },

  // 타이머 연장 (오류신고 프로세스 중 호출)
  extendAlertTimer: () => {
    if (!get().isAlertVisible) return;

    // 기존 타이머 클리어
    if (alertTimerId) {
      clearTimeout(alertTimerId);
      alertTimerId = null;
    }

    console.log('[useAlertStore] 타이머 연장 (1분 추가)');

    // 새 타이머 시작
    alertTimerId = setTimeout(() => {
      console.log('[useAlertStore] 1분 경과, 경고 자동 숨김');
      get().hideAlert();
    }, ALERT_DURATION);
  },
}));
