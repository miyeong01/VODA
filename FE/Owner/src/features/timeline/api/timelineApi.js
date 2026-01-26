import api from '@/shared/api/client'

/**
 * 사건 타임라인 통계 조회
 * GET /events/stores/{storeId}/stats
 */
export const getTimelineStats = async (storeId, { startDate, endDate } = {}) => {
  const params = {}
  if (startDate) params.startDate = startDate
  if (endDate) params.endDate = endDate

  const response = await api.get(`/events/stores/${storeId}/stats`, { params })
  return response.data.data
}

/**
 * 사건 타임라인 조회
 * GET /events/stores/{storeId}
 */
export const getTimelineList = async (storeId, { type, startDate, endDate, lastEventId, size = 10 } = {}) => {
  const params = { size }
  if (type && type !== 'ALL') params.type = type
  if (startDate) params.startDate = startDate
  if (endDate) params.endDate = endDate
  if (lastEventId) params.lastEventId = lastEventId

  const response = await api.get(`/events/stores/${storeId}`, { params })
  return response.data.data
}
