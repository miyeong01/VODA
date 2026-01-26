import { useQuery } from '@tanstack/react-query';
import { getStores } from '../api/storeApi';

/**
 * 점포 목록 조회 커스텀 훅
 * @returns {Object} query 객체
 */
export const useGetStores = () => {
  return useQuery({
    queryKey: ['stores'],
    queryFn: getStores,
    select: (data) => data.data, // response.data.data 추출
    onError: (error) => {
      console.error('점포 목록 조회 실패:', error);
    },
  });
};
