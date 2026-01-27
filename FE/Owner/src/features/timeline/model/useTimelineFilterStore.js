import { create } from 'zustand'

export const useTimelineFilterStore = create((set) => ({
  // 필터 상태
  activeFilter: 'all',

  // 액션
  setActiveFilter: (filter) => set({ activeFilter: filter }),

  resetFilter: () => set({ activeFilter: 'all' }),
}))
