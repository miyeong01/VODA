import { create } from 'zustand';

/**
 * 양방향 통화 상태 관리 (Zustand)
 * Owner ↔ Kiosk 실시간 양방향 음성 통신 전용
 */
const useBidirectionalStore = create((set) => ({
  // ========== 통화 상태 ==========
  isInCall: false,        // 통화 중 여부
  callId: null,           // 통화 ID (백엔드 API용)
  eventId: null,          // 사건 ID (있으면 비디오 버튼 표시)
  callType: null,         // 통화 유형 ('customer-request' | 'theft-detection' | 'manual')
  cameraId: null,         // 현재 보고 있는 카메라 ID

  // ========== OpenVidu 상태 ==========
  session: null,          // OpenVidu Session 객체
  publisher: null,        // 내 음성 송출
  subscriber: null,       // 상대방 음성 수신
  connectionState: 'idle', // 'idle' | 'connecting' | 'connected' | 'failed'
  bidirectionalInstance: null, // OpenViduBidirectional 인스턴스 (전역 공유)

  // ========== 오디오 제어 ==========
  isMuted: false,         // 내 마이크 음소거
  isRemoteMuted: false,   // 상대방 소리 음소거
  volume: 1.0,            // 볼륨 (0.0 ~ 1.0)

  // ========== OpenVidu 액션 ==========
  setSession: (session) => set({ session }),
  setPublisher: (publisher) => set({ publisher }),
  setSubscriber: (subscriber) => set({ subscriber }),
  setBidirectionalInstance: (instance) => set({ bidirectionalInstance: instance }),

  setConnectionState: (state) => {
    set({ connectionState: state });
    console.log('[BidirectionalStore] 연결 상태:', state);
  },

  // ========== 통화 제어 ==========
  startCall: ({ callId = null, eventId = null, callType = 'customer-request', cameraId = null } = {}) => {
    set({
      isInCall: true,
      callId,
      eventId,
      callType,
      cameraId,
      isMuted: false,
    });
    console.log('[BidirectionalStore] 통화 시작:', { callId, eventId, callType, cameraId });
  },

  endCall: () => {
    set({
      isInCall: false,
      callId: null,
      eventId: null,
      callType: null,
      cameraId: null,
      session: null,
      publisher: null,
      subscriber: null,
      connectionState: 'idle',
      isMuted: false,
      isRemoteMuted: false,
      bidirectionalInstance: null,
    });
    console.log('[BidirectionalStore] 통화 종료');
  },

  // ========== 오디오 제어 ==========
  setMuted: (isMuted) => {
    set({ isMuted });
    console.log('[BidirectionalStore] 내 마이크:', isMuted ? '음소거' : '활성');
  },

  toggleMute: () => {
    const { isMuted, bidirectionalInstance } = useBidirectionalStore.getState();
    const newMuted = !isMuted;

    // OpenVidu 인스턴스가 있으면 실제 마이크 제어
    if (bidirectionalInstance?.isConnected()) {
      bidirectionalInstance.setMuted(newMuted);
      console.log('[BidirectionalStore] OpenVidu 마이크 제어:', newMuted ? '음소거' : '활성');
    }

    // 상태 업데이트
    set({ isMuted: newMuted });
    console.log('[BidirectionalStore] 마이크 상태 변경:', newMuted ? '음소거' : '활성');
  },

  setRemoteMuted: (isRemoteMuted) => {
    set({ isRemoteMuted });
    console.log('[BidirectionalStore] 상대방 소리:', isRemoteMuted ? '음소거' : '활성');
  },

  setVolume: (volume) => {
    set({ volume: Math.max(0, Math.min(1, volume)) });
    console.log('[BidirectionalStore] 볼륨:', volume);
  },

  // ========== 추가 제어 ==========
  setEventId: (eventId) => {
    set({ eventId });
    console.log('[BidirectionalStore] 사건 ID 업데이트:', eventId);
  },

  setCamera: (cameraId) => {
    set({ cameraId });
    console.log('[BidirectionalStore] 카메라 변경:', cameraId);
  },

  reset: () => {
    set({
      isInCall: false,
      callId: null,
      eventId: null,
      callType: null,
      cameraId: null,
      session: null,
      publisher: null,
      subscriber: null,
      connectionState: 'idle',
      isMuted: false,
      isRemoteMuted: false,
      volume: 1.0,
    });
    console.log('[BidirectionalStore] 상태 초기화');
  },
}));

export default useBidirectionalStore;
