import api from '@/shared/api/client';

// OpenVidu API는 공통 api 인스턴스 사용 (/api 프록시 경로)
const openviduApi = api;

/**
 * OpenVidu 토큰 발급 API
 * @param {string} sessionId - OpenVidu 세션 ID
 * @param {string} role - 카메라 역할 (OWNER, KIOSK, etc.)
 * @returns {Promise<string>} OpenVidu 연결 토큰
 */
export const fetchOpenViduToken = async (sessionId, role = 'OWNER') => {
  const response = await openviduApi.post(`/sessions/${sessionId}/connections`, { role });
  const data = response.data;
  return data.data?.token || data.token || data.connectionToken || data;
};

export { useOpenViduToken } from './useOpenViduToken';
