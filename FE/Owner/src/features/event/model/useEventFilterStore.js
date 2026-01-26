import { create } from 'zustand'
import { getToday } from '@/shared/lib'

export const useEventFilterStore = create((set) => ({
  // 필터 상태
  activeFilter: 'all',

  // 날짜 상태 (Timeline은 오늘 고정, Records는 범위 선택)
  startDate: getToday(),
  endDate: getToday(),

  // 액션
  setActiveFilter: (filter) => set({ activeFilter: filter }),

  setDateRange: (startDate, endDate) => set({ startDate, endDate }),

  resetToToday: () => {
    const today = getToday()
    set({ startDate: today, endDate: today })
  },
}))
