import api from '@/shared/api/client';

/**
 * 카메라 목록 조회 API
 * GET /cameras/stores/{storeId}
 * @param {number} storeId - 점포 ID
 * @returns {Promise<Array>} 카메라 목록
 */
export const getCameraList = async (storeId) => {
  try {
    const response = await api.get(`/cameras/stores/${storeId}`);
    return response.data;
  } catch (error) {
    console.error('카메라 목록 조회 실패:', error);
    throw error;
  }
};

/**
 * 카메라 이름 수정 API
 * PATCH /cameras/{cameraId}
 * @param {number} cameraId - 수정 대상 카메라 PK (camerald)
 * @param {string} customName - 변경할 카메라 이름
 * @returns {Promise} 수정 결과 (camerald 등)
 */
export const updateCameraName = async (cameraId, customName) => {
  try {
    const response = await api.patch(`/cameras/${cameraId}`, {
      customName: customName
    });
    return response.data;
  } catch (error) {
    console.error('카메라 이름 수정 실패:', error);
    throw error;
  }
};

/**
 * 카메라 등록 API
 * POST /cameras
 * @param {Object} cameraData - 카메라 등록 데이터
 * @param {number} cameraData.storeId - 점포 ID (필수)
 * @param {string} cameraData.role - 카메라 역할 ENUM(KIOSK, MAIN_HALL) (필수)
 * @param {string} cameraData.customName - 카메라 이름 (필수)
 * @param {string} [cameraData.url] - 스트리밍 URL (선택)
 * @returns {Promise} 등록 결과 (cameraId 등)
 */
export const createCamera = async (cameraData) => {
  try {
    const response = await api.post('/cameras', cameraData);
    return response.data;
  } catch (error) {
    console.error('카메라 등록 실패:', error);
    throw error;
  }
};

/**
 * 카메라 삭제 API
 * DELETE /cameras/{cameraId}
 * @param {number} cameraId - 삭제할 카메라 PK
 * @returns {Promise} 삭제 결과 (cameraId 등)
 */
export const deleteCamera = async (cameraId) => {
  try {
    const response = await api.delete(`/cameras/${cameraId}`);
    return response.data;
  } catch (error) {
    console.error('카메라 삭제 실패:', error);
    throw error;
  }
};
