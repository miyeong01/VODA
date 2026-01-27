import { create } from 'zustand'
import { getToday, getDaysAgo } from '@/shared/lib'

export const useRecordsFilterStore = create((set) => ({
  // 필터 상태
  activeFilter: 'all',

  // 날짜 상태 (Records는 기본 일주일, 선택 가능)
  startDate: getDaysAgo(7),
  endDate: getToday(),

  // 액션
  setActiveFilter: (filter) => set({ activeFilter: filter }),

  setDateRange: (startDate, endDate) => set({ startDate, endDate }),

  resetToWeek: () => {
    set({
      startDate: getDaysAgo(7),
      endDate: getToday(),
      activeFilter: 'all',
    })
  },
}))
