import { useMutation } from '@tanstack/react-query';
import { signup } from './index';

/**
 * 회원가입 mutation 훅
 * @returns {Object} mutation 객체
 *
 * Usage:
 * const signupMutation = useSignup();
 * signupMutation.mutate({
 *   email: 'test@ssafy.com',
 *   password: 'password123',
 *   name: '홍길동',
 *   phoneNumber: '010-1234-5678',
 *   serviceAgree: true,
 *   personalInfoAgree: true
 * });
 *
 * Success Response:
 * {
 *   code: 200,
 *   message: "회원가입 성공",
 *   data: {
 *     accessToken: "string",
 *     refreshToken: "string",
 *     email: "12@ssafy.com",
 *     name: "홍길동"
 *   }
 * }
 */
export const useSignup = () => {
  return useMutation({
    mutationFn: (signupData) => signup(signupData),
  });
};