import api from '@/shared/api/client';

/**
 * 통화 수락 API (Owner)
 * @param {number} callId - 통화 ID
 * @returns {Promise<Object>} 통화 응답
 */
export const acceptCall = async (callId) => {
  const response = await api.post('/calls/accept', { callId });
  return response.data.data;
};

/**
 * 통화 거절 API (Owner)
 * @param {number} callId - 통화 ID
 * @returns {Promise<Object>} 통화 응답
 */
export const rejectCall = async (callId) => {
  const response = await api.post('/calls/reject', { callId });
  return response.data.data;
};

/**
 * 통화 종료 API
 * @param {number} callId - 통화 ID
 * @returns {Promise<Object>} 통화 종료 응답
 */
export const endCall = async (callId) => {
  const response = await api.post('/calls/end', { callId });
  return response.data.data;
};
