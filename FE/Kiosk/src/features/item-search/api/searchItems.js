import { api } from '@/shared/api/client';

export const searchItems = async (keyword) => {
  const response = await api.get('/kiosk/items/search', {
    params: { keyword },
  });
  return response.data;
};