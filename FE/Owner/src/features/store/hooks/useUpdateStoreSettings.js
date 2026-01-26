import { useMutation, useQueryClient } from '@tanstack/react-query';
import { updateStoreSettings } from '../api/storeApi';

/**
 * 점포 설정 수정 커스텀 훅
 * @returns {Object} mutation 객체
 */
export const useUpdateStoreSettings = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ storeId, settingsData }) => updateStoreSettings(storeId, settingsData),
    onSuccess: (data, variables) => {
      // 점포 설정 캐시 무효화하여 자동 재조회
      queryClient.invalidateQueries(['storeSettings', variables.storeId]);
      // 점포 목록도 갱신 (myStores가 포함되어 있으므로)
      queryClient.invalidateQueries(['stores']);
    },
    onError: (error) => {
      console.error('점포 설정 수정 실패:', error);
    },
  });
};
