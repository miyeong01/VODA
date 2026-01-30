import { api } from '@/shared/api/client';

/**
 * 결제종료 API
 * @param {string} sessionId - 세션 ID
 */
export const endPayment = async (sessionId) => {
  const response = await api.post('/kiosk/payment/end', {
    sessionId,
  });
  return response.data;
};