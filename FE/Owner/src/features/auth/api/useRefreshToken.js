import { useMutation } from '@tanstack/react-query';
import { refreshToken } from './index';

/**
 * 토큰 재발급 Mutation Hook
 * @returns {Object} React Query mutation object
 */
export const useRefreshToken = () => {
  return useMutation({
    mutationFn: (refreshToken) => refreshToken(refreshToken),
  });
};