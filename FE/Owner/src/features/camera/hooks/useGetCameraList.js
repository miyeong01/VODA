import { useQuery } from '@tanstack/react-query';
import { getCameraList } from '../api/cameraApi';

/**
 * 카메라 목록 조회 커스텀 훅
 * @param {number} storeId - 점포 ID
 * @returns {Object} query 객체
 */
export const useGetCameraList = (storeId) => {
  return useQuery({
    queryKey: ['cameraList', storeId],
    queryFn: () => getCameraList(storeId),
    enabled: !!storeId,
    select: (data) => data.data,
  });
};