import { create } from 'zustand';
import { persist } from 'zustand/middleware';

/**
 * Kiosk 점포 설정 전역 상태 (Zustand)
 * localStorage에 persist하여 새로고침/재시작 시에도 유지
 */
const useKioskStore = create(
  persist(
    (set, get) => ({
      // 점포 정보
      storeId: null,
      sessionId: null,
      storeName: null,

      // 점포 설정
      setStore: (storeInfo) => {
        set({
          storeId: storeInfo.storeId,
          sessionId: storeInfo.sessionId,
          storeName: storeInfo.name,
        });
        console.log('[KioskStore] 점포 설정:', storeInfo);
      },

      // 점포 설정 초기화
      clearStore: () => {
        set({
          storeId: null,
          sessionId: null,
          storeName: null,
        });
        console.log('[KioskStore] 점포 설정 초기화');
      },

      // 설정 완료 여부
      isConfigured: () => {
        const { storeId, sessionId } = get();
        return !!(storeId && sessionId);
      },
    }),
    {
      name: 'kiosk-store', // localStorage key
    }
  )
);

export default useKioskStore;
