import { create } from 'zustand'
import { persist } from 'zustand/middleware'

/**
 * 사이드바 토글 상태 관리
 * - 전역에서 사이드바 접힘/펼침 상태 공유
 * - localStorage에 저장하여 새로고침 시에도 유지
 */
export const useSidebarStore = create(
    persist(
        (set) => ({
            isCollapsed: false,

            toggleSidebar: () => set((state) => ({ isCollapsed: !state.isCollapsed })),

            setSidebarCollapsed: (collapsed) => set({ isCollapsed: collapsed }),
        }),
        {
            name: 'sidebar-storage', // localStorage key
        }
    )
)
