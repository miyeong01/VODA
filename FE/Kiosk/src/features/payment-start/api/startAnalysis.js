import { api } from '@/shared/api/client';
import useKioskStore from '@/features/store/model/useKioskStore';

/**
 * 상품 분석 시작 API
 * @returns {Promise<{ analysisSessionId: string, detectedItems: Array }>}
 */
export const startAnalysis = async () => {
  // localStorage에서 storeId 가져오기
  const storeId = useKioskStore.getState().storeId;

  if (!storeId) {
    throw new Error('StoreId가 설정되지 않았습니다. /dev/publisher에서 설정해주세요.');
  }

  // storeId를 path variable로 전달
  const response = await api.post(`/kiosk/${storeId}/analysis/start`, {});
  // BE ResTemplate 구조: { data: { analysisSessionId, detectedItems } }
  return response.data.data;
};