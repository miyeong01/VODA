import axios from 'axios';

// OpenVidu API는 /api prefix 없이 직접 /sessions로 요청
const openviduApi = axios.create({
  baseURL: import.meta.env.VITE_API_TARGET || 'http://localhost:8080',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const fetchPublishToken = async (sessionId, cameraName) => {
  console.log('fewafew')
  const response = await openviduApi.post(`/sessions/${sessionId}/connections`, {
    data: JSON.stringify({ name: cameraName }),
  });
  const data = response.data;
  return data.data?.token || data.token || data.connectionToken || data;
};
