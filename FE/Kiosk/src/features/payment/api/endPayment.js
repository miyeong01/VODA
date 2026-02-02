import { api } from '@/shared/api/client';

/**
 * 결제종료 API
 * @param {string} analysisSessionId - 분석 세션 ID (path variable)
 * @param {string} sessionId - OpenVidu 세션 ID (AI 제어용)
 * @param {boolean} hasMismatch - 불일치 여부
 */
export const endPayment = async (analysisSessionId, sessionId, hasMismatch) => {
  // analysisSessionId를 path variable로 전달
  const response = await api.post(`/kiosk/${analysisSessionId}/payment/end`, {
    sessionId,  // OpenVidu sessionId (AI 제어용)
    hasMismatch,
  });
  return response.data;
};