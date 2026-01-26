import { create } from 'zustand'
import { getToday } from '@/shared/lib'

export const useTimelineFilterStore = create((set) => ({
  // 필터 상태
  activeFilter: 'all',

  // 날짜 상태 (타임라인은 오늘 고정)
  startDate: getToday(),
  endDate: getToday(),

  // 액션
  setActiveFilter: (filter) => set({ activeFilter: filter }),

  resetToToday: () => {
    const today = getToday()
    set({ startDate: today, endDate: today, activeFilter: 'all' })
  },
}))
