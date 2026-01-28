import api from '@/shared/api/client';

/**
 * TTS 생성 상태 조회 API (Long Polling)
 * @param {number} storeId - 점포 ID
 * @returns {Promise<{greetingVoiceUrl: string, suspiciousVoiceUrl: string, longTermStayVoiceUrl: string}>}
 */
export const getTtsStatus = async (storeId) => {
  const response = await api.get(`/stores/${storeId}/voice-status`);
  return response.data;
};