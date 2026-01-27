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
 * 점포 설정 상세 조회 API
 * GET /stores/{storeId}/settings
 * @param {number} storeId - 점포 ID
 * @returns {Promise<Object>} 점포 설정 및 점포 목록
 */
export const getStoreSettings = async (storeId) => {
  const response = await api.get(`/stores/${storeId}/settings`);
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

/**
 * 점포 설정 수정 API
 * PATCH /stores/{storeId}/settings
 * @param {number} storeId - 점포 ID
 * @param {Object} settingsData - 수정할 설정 정보 (모든 필드 선택적)
 * @param {string} settingsData.greetingMsg - 입장 인사말
 * @param {string} settingsData.suspiciousMsg - 의심 행동 경고 문구
 * @param {string} settingsData.longTermStayMsg - 장기 체류 경고 문구
 * @param {boolean} settingsData.enableRealtimeAlarm - 실시간 알림 활성화
 * @param {boolean} settingsData.enableCustomerCall - 고객 호출 활성화
 * @param {string} settingsData.callStartTime - 호출 시작 시간 (HH:mm)
 * @param {string} settingsData.callEndTime - 호출 종료 시간 (HH:mm)
 * @returns {Promise<Object>} 수정된 점포 설정 및 점포 목록
 */
export const updateStoreSettings = async (storeId, settingsData) => {
  const response = await api.patch(`/stores/${storeId}/settings`, settingsData);
  return response.data;
};

/**
 * 점포 삭제 API
 * DELETE /stores/{storeId}
 * @param {number} storeId - 삭제할 점포 ID
 * @returns {Promise<Object>} 삭제된 점포 ID
 */
export const deleteStore = async (storeId) => {
  const response = await api.delete(`/stores/${storeId}`);
  return response.data;
};

export const storeApi = {
  getStores,
  getStoreSettings,
  createStore,
  updateStoreSettings,
  deleteStore,
};
