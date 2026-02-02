import { api } from '@/shared/api/client';

export const fetchPublishToken = async (sessionId, cameraName) => {
  console.log('fewafew')
  const response = await api.post(`/sessions/${sessionId}/connections`, {
    data: JSON.stringify({ role: cameraName }),
  });
  const data = response.data;
  return data.data?.token || data.token || data.connectionToken || data;
};
