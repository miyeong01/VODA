import api from '@/shared/api/client';

/**
 * 카메라 목록 조회 API
 * GET /cameras/stores/{storeId}
 * @param {number} storeId - 점포 ID
 * @returns {Promise<Array>} 카메라 목록
 */
export const getCameraList = async (storeId) => {
  const response = await api.get(`/cameras/stores/${storeId}`);
  return response.data;
};