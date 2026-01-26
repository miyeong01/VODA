import { useQuery } from '@tanstack/react-query';
import { getStoreSettings } from '../api/storeApi';

/**
 * 점포 설정 상세 조회 커스텀 훅
 * @param {number} storeId - 점포 ID
 * @returns {Object} query 객체
 */
export const useGetStoreSettings = (storeId) => {
  return useQuery({
    queryKey: ['storeSettings', storeId],
    queryFn: () => getStoreSettings(storeId),
    enabled: !!storeId, // storeId가 있을 때만 쿼리 실행
    select: (data) => data.data, // response.data.data 추출
    onError: (error) => {
      console.error('점포 설정 조회 실패:', error);
    },
  });
};
