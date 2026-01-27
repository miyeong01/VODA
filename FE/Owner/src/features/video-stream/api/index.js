// FE/Kiosk/src/shared/api/fetchStreamToken.js (예상 경로)

import api from '@/shared/api/client';

export const fetchStreamToken = async (sessionId) => {
  // 수정한 부분: 두 번째 인자로 {}를 추가했습니다.
  const response = await api.post(`/sessions/${sessionId}/connections`, {}); 
  
  const data = response.data;
  return data.data?.token || data.token || data.connectionToken || data;
};