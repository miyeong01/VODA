import { create } from 'zustand';

/**
 * 음성 스트림 상태 전역 관리 (Zustand)
 * Owner → Kiosk 단방향 음성 수신
 */
const useAudioStore = create((set) => ({
  session: null,
  subscriber: null,
  connectionState: 'idle',
  isReceiving: false,
  volume: 1.0,
  isMuted: false,

  setSession: (session) => set({ session }),

  setSubscriber: (subscriber) => set({ subscriber }),

  setConnectionState: (state) => {
    set({ connectionState: state });
    console.log('[AudioStore] 연결 상태:', state);
  },

  setReceiving: (isReceiving) => {
    set({ isReceiving });
    console.log('[AudioStore] 수신 중:', isReceiving);
  },

  setVolume: (volume) => {
    set({ volume: Math.max(0, Math.min(1, volume)) });
  },

  toggleMute: () => {
    set((state) => {
      const newMuted = !state.isMuted;
      console.log('[AudioStore] 음소거:', newMuted);
      return { isMuted: newMuted };
    });
  },

  setMuted: (muted) => {
    set({ isMuted: muted });
    console.log('[AudioStore] 음소거 설정:', muted);
  },

  reset: () => {
    set({
      session: null,
      subscriber: null,
      connectionState: 'idle',
      isReceiving: false,
      volume: 1.0,
      isMuted: false,
    });
    console.log('[AudioStore] 상태 초기화');
  },
}));

export default useAudioStore;
