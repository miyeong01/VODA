import { useMutation } from '@tanstack/react-query';
import { createStore } from '../api/storeApi';

/**
 * 점포 등록 커스텀 훅
 * @returns {Object} mutation 객체
 */
export const useCreateStore = () => {
  return useMutation({
    mutationFn: createStore,
    onSuccess: (data) => {
      console.log('점포 등록 성공:', data);
    },
    onError: (error) => {
      console.error('점포 등록 실패:', error);

      // API 에러 응답 처리
      if (error.response) {
        const { code, message } = error.response.data;
        console.error(`에러 코드: ${code}, 메시지: ${message}`);
      }
    },
  });
};
