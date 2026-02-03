import { create } from 'zustand';

/**
 * 양방향 통화 상태 관리 (Zustand)
 */
const useBidirectionalStore = create((set) => ({
  callId: null,          // 통화 ID (백엔드 API용)
  session: null,
  publisher: null,       // 내 음성 송출
  subscriber: null,      // 상대방 음성 수신
  bidirectionalInstance: null,  // OpenViduBidirectional 인스턴스 (전역 공유)
  connectionState: 'idle',
  isReceiving: false,    // 상대방 음성 수신 중
  isMuted: false,        // 내 마이크 음소거
  isRemoteMuted: false,  // 상대방 소리 음소거
  volume: 1.0,

  setCallId: (callId) => set({ callId }),
  setSession: (session) => set({ session }),
  setPublisher: (publisher) => set({ publisher }),
  setSubscriber: (subscriber) => set({ subscriber }),
  setBidirectionalInstance: (instance) => set({ bidirectionalInstance: instance }),

  setConnectionState: (state) => {
    set({ connectionState: state });
    console.log('[BidirectionalStore] 연결 상태:', state);
  },

  setReceiving: (isReceiving) => {
    set({ isReceiving });
    console.log('[BidirectionalStore] 수신 중:', isReceiving);
  },

  setMuted: (isMuted) => {
    set({ isMuted });
    console.log('[BidirectionalStore] 내 마이크:', isMuted ? '음소거' : '활성');
  },

  setRemoteMuted: (isRemoteMuted) => {
    set({ isRemoteMuted });
    console.log('[BidirectionalStore] 상대방 소리:', isRemoteMuted ? '음소거' : '활성');
  },

  setVolume: (volume) => {
    set({ volume: Math.max(0, Math.min(1, volume)) });
  },

  reset: () => {
    set({
      callId: null,
      session: null,
      publisher: null,
      subscriber: null,
      bidirectionalInstance: null,
      connectionState: 'idle',
      isReceiving: false,
      isMuted: false,
      isRemoteMuted: false,
      volume: 1.0,
    });
    console.log('[BidirectionalStore] 상태 초기화');
  },
}));

export default useBidirectionalStore;
