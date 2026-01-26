import { useMutation } from '@tanstack/react-query';
import { logout } from './index';

/**
 * 로그아웃 Mutation Hook
 * @returns {Object} React Query mutation object
 */
export const useLogout = () => {
  return useMutation({
    mutationFn: (email) => logout(email),
  });
};