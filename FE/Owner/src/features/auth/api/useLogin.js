import { useMutation } from '@tanstack/react-query';
import { login } from './index';

/**
 * 로그인 mutation 훅
 * @returns {Object} mutation 객체
 *
 * Usage:
 * const loginMutation = useLogin();
 * loginMutation.mutate({ email: 'test@ssafy.com', password: 'password' });
 *
 * Success Response:
 * {
 *   code: 200,
 *   message: "로그인 성공",
 *   data: {
 *     accessToken: "string",
 *     refreshToken: "string",
 *     email: "12@ssafy.com",
 *     name: "홍길동"
 *   }
 * }
 */
export const useLogin = () => {
  return useMutation({
    mutationFn: (credentials) => login(credentials),
  });
};
