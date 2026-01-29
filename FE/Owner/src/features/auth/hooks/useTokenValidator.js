import { useState, useEffect } from 'react';
import { useAuthStore } from '../model/useAuthStore';
import { refreshToken as refreshTokenApi } from '../api/index';

/**
 * 앱 시작 시 토큰 유효성을 검증하는 훅
 * - localStorage에 저장된 토큰이 유효한지 확인
 * - 유효하지 않으면 로그아웃 처리
 */
export function useTokenValidator() {
  const [isValidating, setIsValidating] = useState(true);
  const { refreshToken, updateTokens, clearAuth, isAuthenticated } = useAuthStore();

  useEffect(() => {
    const validateToken = async () => {
      // 토큰이 없으면 검증 불필요
      if (!refreshToken || !isAuthenticated) {
        setIsValidating(false);
        return;
      }

      try {
        // refresh 토큰으로 유효성 검증
        const response = await refreshTokenApi(refreshToken);
        const { accessToken: newAccessToken, refreshToken: newRefreshToken } = response.data;

        // 새 토큰으로 업데이트
        updateTokens(newAccessToken, newRefreshToken);
        console.log('[TokenValidator] 토큰 검증 성공');
      } catch (error) {
        // 토큰이 유효하지 않으면 로그아웃
        console.log('[TokenValidator] 토큰 만료 - 로그아웃 처리');
        clearAuth();
      } finally {
        setIsValidating(false);
      }
    };

    validateToken();
  }, []); // 앱 시작 시 1회만 실행

  return { isValidating };
}