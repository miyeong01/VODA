import { api } from '@/shared/api/client';

/**
 * 점포 정보 조회 API
 * GET /stores/{storeId}
 * @param {number} storeId - 점포 ID
 * @returns {Promise<Object>} 점포 정보 { storeId, sessionId, name, location, ... }
 */
export const getStoreInfo = async (storeId) => {
  const response = await api.get(`/stores/${storeId}`);
  return response.data;
};
