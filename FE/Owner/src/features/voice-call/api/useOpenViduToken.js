import { useMutation } from '@tanstack/react-query';
import { fetchOpenViduToken } from './index';

/**
 * OpenVidu 토큰 발급 훅
 * @returns {Object} React Query mutation 객체
 */
export const useOpenViduToken = () => {
  return useMutation({
    mutationFn: ({ sessionId, role }) => fetchOpenViduToken(sessionId, role),
  });
};
