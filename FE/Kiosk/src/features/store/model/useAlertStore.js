import { create } from 'zustand';

export const useAlertStore = create((set) => ({
  // 경고 상태
  isAlertVisible: false,
  alertType: null, // 'THEFT', 'MISMATCH' 등
  alertMessage: null,
  voiceUrl: null,
  eventId: null, // 오류신고용 이벤트 ID

  // 경고 표시
  showAlert: (notification) => {
    set({
      isAlertVisible: true,
      alertType: notification.type,
      alertMessage: notification.message,
      voiceUrl: notification.voiceUrl || null,
      eventId: notification.eventId || null,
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
  },

  // 경고 숨기기
  hideAlert: () => {
    set({
      isAlertVisible: false,
      alertType: null,
      alertMessage: null,
      voiceUrl: null,
      eventId: null,
    });
  },
}));
