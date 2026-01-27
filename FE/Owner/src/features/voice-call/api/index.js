import axios from 'axios';

// OpenVidu API는 /api prefix 없이 직접 /sessions로 요청
const openviduApi = axios.create({
  baseURL: import.meta.env.VITE_API_TARGET || 'http://localhost:8080',
  headers: {
    'Content-Type': 'application/json',
  },
});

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
