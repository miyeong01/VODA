import { api } from '@/shared/api/client';

/**
 * 오류신고 API
 * @param {Object} params
 * @param {number} params.eventId - 이벤트 ID
 * @param {boolean} params.errorCheck - 체크박스 값
 * @param {string} params.errorComment - 소명 내용
 * @returns {Promise<Object>} 응답
 */
export const reportError = async ({ eventId, errorCheck, errorComment }) => {
  const response = await api.post(`/kiosk/events/${eventId}/error-report`, {
    errorCheck,
    errorComment,
  });
  return response.data;
};
