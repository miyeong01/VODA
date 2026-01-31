import { api } from '@/shared/api/client';

/**
 * 결제종료 API
 * @param {string} sessionId - 세션 ID
 * @param {boolean} hasMismatch - 불일치 여부
 */
export const endPayment = async (sessionId, hasMismatch) => {
  const response = await api.post('/kiosk/payment/end', {
    sessionId,
    hasMismatch,
  });
  return response.data;
};