import { api } from '@/shared/api/client';

/**
 * 결제하기 API
 * @param {string} analysisSessionId - 분석 세션 ID (path variable)
 * @param {Array<{name: string, count: number}>} customerItems - 고객이 입력한 상품 목록
 * @returns {Promise<{hasMismatch: boolean, eventId: number, mismatchItems: Array}>}
 */
export const processPayment = async (analysisSessionId, customerItems) => {
  // analysisSessionId를 path variable로 전달
  const response = await api.post(`/kiosk/${analysisSessionId}/payment`, {
    customerItems,
  });
  return response.data;
};