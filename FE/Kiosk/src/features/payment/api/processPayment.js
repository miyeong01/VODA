import { api } from '@/shared/api/client';

/**
 * 결제하기 API
 * @param {number} analysisSessionId - 분석 세션 ID
 * @param {Array<{name: string, count: number}>} customerItems - 고객이 입력한 상품 목록
 * @returns {Promise<{hasMismatch: boolean, eventId: number, mismatchItems: Array}>}
 */
export const processPayment = async (analysisSessionId, customerItems) => {
  const response = await api.post('/kiosk/payment', {
    analysisSessionId,
    customerItems,
  });
  return response.data;
};