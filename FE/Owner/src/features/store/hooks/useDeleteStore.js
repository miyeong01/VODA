import { useMutation, useQueryClient } from '@tanstack/react-query';
import { deleteStore } from '../api/storeApi';

/**
 * 점포 삭제 커스텀 훅
 * @returns {Object} mutation 객체
 */
export const useDeleteStore = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (storeId) => deleteStore(storeId),
    onSuccess: () => {
      // 점포 목록 캐시 무효화
      queryClient.invalidateQueries(['stores']);
      // 점포 설정 캐시도 무효화
      queryClient.invalidateQueries(['storeSettings']);
    },
    onError: (error) => {
      console.error('점포 삭제 실패:', error);
    },
  });
};