import axios from 'axios';

// OpenVidu API는 /api prefix 없이 직접 /sessions로 요청
const API_BASE_URL = import.meta.env.VITE_API_TARGET || 'http://localhost:8080';

/**
 * OpenVidu 토큰 발급 API
 * @param {string} sessionId - OpenVidu 세션 ID
 * @param {string} role - 카메라 역할
 * @returns {Promise<string>} OpenVidu 연결 토큰
 */
export const fetchAudioToken = async (sessionId, role = 'KIOSK') => {
  const response = await axios.post(`${API_BASE_URL}/sessions/${sessionId}/connections`, { role });
  const data = response.data;
  return data.data?.token || data.token || data.connectionToken || data;
};
