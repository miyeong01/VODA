import { api } from '@/shared/api/client';

export const startAnalysis = async (storeId) => {
  // 요청 바디는 비워둠 (헤더에 시리얼 번호 포함됨)
  const response = await api.post('/kiosk/analysis/start', {});
  return response.data;
};