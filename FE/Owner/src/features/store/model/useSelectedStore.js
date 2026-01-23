import { create } from 'zustand';
import { persist } from 'zustand/middleware';

/**
 * 선택된 점포 상태 전역 관리 (Zustand)
 * localStorage에 persist하여 새로고침 시에도 유지
 */
const useSelectedStore = create(
  persist(
    (set) => ({
      // 선택된 점포 ID
      selectedStoreId: null,

      // 점포 선택
      setSelectedStore: (storeId) => {
        set({ selectedStoreId: storeId });
        console.log('[Store] 점포 선택:', storeId);
      },

      // 점포 선택 해제
      clearSelectedStore: () => {
        set({ selectedStoreId: null });
        console.log('[Store] 점포 선택 해제');
      },
    }),
    {
      name: 'selected-store', // localStorage key
    }
  )
);

export default useSelectedStore;
