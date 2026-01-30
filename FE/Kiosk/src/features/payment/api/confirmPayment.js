import { api } from '@/shared/api/client';

/**
 * 결제확인 API
 * @param {string} analysisSessionId - 분석 세션 ID
 * @returns {Promise<{success: boolean, hasMismatch: boolean, eventId: number|null}>}
 */
export const confirmPayment = async (analysisSessionId) => {
  const response = await api.post('/kiosk/payment/confirm', {
    analysisSessionId,
  });
  return response.data;
};