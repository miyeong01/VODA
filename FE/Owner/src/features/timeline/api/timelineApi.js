import api from '@/shared/api/client'

/**
 * 사건 타임라인 통계 조회
 * GET /events/stores/{storeId}/stats
 * - 날짜 파라미터 없음 (서버에서 오늘 기준으로 처리)
 */
export const getTimelineStats = async (storeId) => {
  const response = await api.get(`/events/stores/${storeId}/stats`)
  return response.data.data
}

/**
 * 사건 타임라인 조회
 * GET /events/stores/{storeId}
 * - 날짜 파라미터 없음 (서버에서 오늘 기준으로 처리)
 */
export const getTimelineList = async (storeId, { type, lastEventId, size = 10 } = {}) => {
  const params = { size }
  if (type && type !== 'ALL') params.type = type
  if (lastEventId) params.lastEventId = lastEventId

  const response = await api.get(`/events/stores/${storeId}`, { params })
  return response.data.data
}
