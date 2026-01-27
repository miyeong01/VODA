import { create } from 'zustand';

/**
 * 음성 통화 상태 전역 관리 (Zustand)
 * OpenVidu 기반 WebRTC 통신
 */
const useCallStore = create((set, get) => ({
  // ========== 현재 상태 ==========
  isInCall: false,        // 통화 중 여부
  isMuted: false,         // 마이크 음소거 여부
  eventId: null,          // 사건 ID (있으면 비디오 버튼 표시)
  callType: null,         // 통화 유형 ('customer-request' | 'theft-detection' | 'manual')
  cameraId: null,         // 현재 보고 있는 카메라 ID

  // ========== OpenVidu 상태 ==========
  session: null,          // OpenVidu Session 객체
  publisher: null,        // OpenVidu Publisher (로컬 오디오)
  subscriber: null,       // OpenVidu Subscriber (원격 오디오)
  connectionState: 'idle', // 'idle' | 'connecting' | 'connected' | 'failed'
  isPushing: false,       // Push-to-Talk 중 여부

  // ========== 액션 ==========

  /**
   * 통화 시작
   * @param {Object} options
   * @param {string|null} options.eventId - 사건 ID
   * @param {string|null} options.callType - 통화 유형
   * @param {string|null} options.cameraId - 카메라 ID
   */
  startCall: ({ eventId = null, callType = 'manual', cameraId = null } = {}) => {
    set({
      isInCall: true,
      isMuted: false,
      eventId,
      callType,
      cameraId,
    });

    console.log('[Call] 통화 시작:', {
      eventId,
      callType,
      cameraId,
      timestamp: new Date().toISOString(),
    });

    // TODO: WebRTC 연결 시작
    // await webRTCService.connect({ ... });
  },

  /**
   * 통화 종료
   */
  endCall: () => {
    const { callType, eventId } = get();

    console.log('[Call] 통화 종료:', {
      callType,
      eventId,
      timestamp: new Date().toISOString(),
    });

    // TODO: WebRTC 연결 해제
    // await webRTCService.disconnect();

    set({
      isInCall: false,
      isMuted: false,
      eventId: null,
      callType: null,
      cameraId: null,
    });
  },

  /**
   * 마이크 음소거 토글
   * @returns {boolean} 새로운 음소거 상태
   */
  toggleMute: () => {
    const newMutedState = !get().isMuted;
    set({ isMuted: newMutedState });

    console.log('[Call] 마이크 상태:', newMutedState ? '음소거' : '음소거 해제');

    // TODO: WebRTC 오디오 트랙 제어
    // localStream.getAudioTracks().forEach(track => {
    //   track.enabled = !newMutedState;
    // });

    return newMutedState;
  },

  /**
   * 마이크 음소거 상태 직접 설정
   * @param {boolean} muted
   */
  setMuted: (muted) => {
    set({ isMuted: muted });
    console.log('[Call] 마이크 강제 설정:', muted ? '음소거' : '음소거 해제');

    // TODO: WebRTC 오디오 트랙 제어
  },

  /**
   * 사건 ID 업데이트 (통화 중 사건 발생 시)
   * @param {string|null} eventId
   */
  setEventId: (eventId) => {
    set({ eventId });
    console.log('[Call] 사건 ID 업데이트:', eventId);
  },

  /**
   * 카메라 변경
   * @param {string} cameraId
   */
  setCamera: (cameraId) => {
    set({ cameraId });
    console.log('[Call] 카메라 변경:', cameraId);
  },

  // ========== OpenVidu 액션 ==========

  setSession: (session) => {
    set({ session });
  },

  setPublisher: (publisher) => {
    set({ publisher });
  },

  setSubscriber: (subscriber) => {
    set({ subscriber });
  },

  setConnectionState: (state) => {
    set({ connectionState: state });
    console.log('[Call] 연결 상태:', state);
  },

  setPushing: (isPushing) => {
    set({ isPushing });
    console.log('[Call] Push-to-Talk:', isPushing ? '활성' : '비활성');
  },
}));

export default useCallStore;
