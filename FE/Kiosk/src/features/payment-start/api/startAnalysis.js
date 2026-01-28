import { api } from '@/shared/api/client';

export const startAnalysis = async (storeId) => {
  const response = await api.post('/kiosk/analysis/start', { storeId });
  return response.data;
};