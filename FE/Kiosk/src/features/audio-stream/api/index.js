import { api } from '@/shared/api/client';

/**
 * OpenVidu 토큰 발급 API
 * @param {string} sessionId - OpenVidu 세션 ID
 * @param {string} role - 카메라 역할
 * @returns {Promise<string>} OpenVidu 연결 토큰
 */
export const fetchAudioToken = async (sessionId, role = 'KIOSK') => {
  const response = await api.post(`/sessions/${sessionId}/connections`, { role });
  const data = response.data;
  return data.data?.token || data.token || data.connectionToken || data;
};
