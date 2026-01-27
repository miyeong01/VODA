import { create } from 'zustand';

/**
 * 통화 요청 상태 관리 (Zustand)
 * Kiosk에서 Owner에게 통화 요청
 */
const useCallRequestStore = create((set) => ({
  // 상태
  requestStatus: 'idle', // 'idle' | 'requesting' | 'accepted' | 'rejected' | 'timeout'
  requestId: null,       // 요청 ID

  // 액션
  startRequest: (requestId = null) => {
    set({ requestStatus: 'requesting', requestId });
    console.log('[CallRequest] 통화 요청 시작:', requestId);
  },

  acceptRequest: () => {
    set({ requestStatus: 'accepted' });
    console.log('[CallRequest] 통화 수락됨');
  },

  rejectRequest: () => {
    set({ requestStatus: 'rejected', requestId: null });
    console.log('[CallRequest] 통화 거절됨');
  },

  timeoutRequest: () => {
    set({ requestStatus: 'timeout', requestId: null });
    console.log('[CallRequest] 통화 요청 타임아웃');
  },

  resetRequest: () => {
    set({ requestStatus: 'idle', requestId: null });
    console.log('[CallRequest] 상태 초기화');
  },
}));

export default useCallRequestStore;
