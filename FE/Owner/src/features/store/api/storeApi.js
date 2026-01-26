import api from '@/shared/api/client';

/**
 * 점포 목록 조회 API
 * GET /stores
 * @returns {Promise<Array>} 점포 목록
 */
export const getStores = async () => {
  const response = await api.get('/stores');
  return response.data;
};

/**
 * 점포 등록 API
 * POST /stores
 * @param {Object} storeData - 점포 정보
 * @param {string} storeData.name - 점포명 (필수)
 * @param {string} storeData.location - 점포 위치 (필수)
 * @returns {Promise<Object>} 생성된 점포 정보
 */
export const createStore = async (storeData) => {
  const response = await api.post('/stores', storeData);
  return response.data;
};

export const storeApi = {
  getStores,
  createStore,
};
