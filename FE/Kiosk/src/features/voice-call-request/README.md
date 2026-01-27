# Code Review

## 2026-01-26

### 1. models/
상태 관리에서  

connected 상태 추가  

기존
accepted 상태로 관리  

변화  
accepted, connected 두가지 상태  
accepted : 핸드 쉐이크 상태  
connected : 실제 RTC 연결 성공(통화 시작)  

### 2. Handling Errors
RTC는 다양한 요인으로 연결이 실패할 수 있다.  
requestStatus에 error 타입 명시


## Upgrade Code
```js
import { create } from 'zustand';

/**
 * Call Request State Management
 * Handles the signaling lifecycle between the Kiosk and the Owner.
 */
const useCallRequestStore = create((set) => ({
  // State definitions
  // Added 'connected' and 'error' for a complete lifecycle
  requestStatus: 'idle', // 'idle' | 'requesting' | 'accepted' | 'connected' | 'rejected' | 'timeout' | 'error'
  requestId: null,
  errorMessage: null,

  // Actions
  startRequest: (requestId) => {
    set({ requestStatus: 'requesting', requestId, errorMessage: null });
    console.log(`[CallRequest] Initiating call request: ${requestId}`);
  },

  // Transitions to 'accepted' when the Owner clicks the button
  acceptRequest: () => {
    set({ requestStatus: 'accepted' });
    console.log('[CallRequest] Request accepted by Owner. Establishing connection...');
  },

  // New: Specific action for when the RTC stream is actually live
  onConnectionEstablished: () => {
    set({ requestStatus: 'connected' });
    console.log('[CallRequest] Media stream connected successfully.');
  },

  rejectRequest: () => {
    set({ requestStatus: 'rejected', requestId: null });
    console.warn('[CallRequest] Call was declined by the Owner.');
  },

  handleError: (message) => {
    set({ requestStatus: 'error', errorMessage: message });
    console.error(`[CallRequest] Error occurred: ${message}`);
  },

  resetRequest: () => {
    set({ requestStatus: 'idle', requestId: null, errorMessage: null });
    console.log('[CallRequest] State reset to default.');
  },
}));

export default useCallRequestStore;
```