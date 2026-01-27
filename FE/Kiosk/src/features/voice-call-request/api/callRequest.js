import { api } from '@/shared/api/client';

/**
 * 통화 요청 API
 * @param {Object} params
 * @param {number} params.storeId - 매장 ID
 * @param {string} params.kioskId - 키오스크 ID
 * @param {string} params.reason - 요청 사유
 * @returns {Promise<Object>} 통화 요청 응답
 */
export const requestCall = async ({ storeId, kioskId, reason = '고객 지원 요청' }) => {
  const response = await api.post('/api/call/request', {
    storeId,
    kioskId,
    reason,
  });
  return response.data.data; // { callId, sessionId, status, createdAt }
};

/**
 * 통화 종료 API
 * @param {string} callId - 통화 ID
 * @returns {Promise<Object>} 통화 종료 응답
 */
export const endCall = async (callId) => {
  const response = await api.post('/api/call/end', {
    callId,
  });
  return response.data.data;
};
