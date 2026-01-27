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

/**
 * 카메라 이름 수정 API
 * PATCH /cameras/{cameraId}
 * @param {number} cameraId - 수정 대상 카메라 PK (camerald) 
 * @param {string} customName - 변경할 카메라 이름
 * @returns {Promise} 수정 결과 (camerald 등)
 */
export const updateCameraName = async (cameraId, customName) => {
  const response = await api.patch(`/cameras/${cameraId}`, {
    customName: customName 
  });
  
  return response.data;
};