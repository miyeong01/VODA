import { create } from 'zustand';
import { persist } from 'zustand/middleware';

/**
 * 인증 상태 관리 스토어
 * - localStorage에 자동 저장/복원
 * - accessToken, refreshToken, 사용자 정보 관리
 */
export const useAuthStore = create(
  persist(
    (set) => ({
      // 상태
      accessToken: null,
      refreshToken: null,
      user: null,
      isAuthenticated: false,

      // 로그인 성공 시 호출
      setAuth: (data) =>
        set({
          accessToken: data.accessToken,
          refreshToken: data.refreshToken,
          user: {
            email: data.email,
            name: data.name,
          },
          isAuthenticated: true,
        }),

      // 로그아웃
      clearAuth: () =>
        set({
          accessToken: null,
          refreshToken: null,
          user: null,
          isAuthenticated: false,
        }),

      // 액세스 토큰 갱신
      updateAccessToken: (accessToken) =>
        set({
          accessToken,
        }),

      // 토큰 갱신 (access + refresh)
      updateTokens: (accessToken, refreshToken) =>
        set({
          accessToken,
          refreshToken,
        }),
    }),
    {
      name: 'auth-storage',
    }
  )
);
