import api from '@/shared/api/client'

/**
 * 사건 상세 조회
 * GET /events/{eventId}
 */
export const getEventDetail = async (eventId) => {
  const response = await api.get(`/events/${eventId}`)
  return response.data.data
}

/**
 * 사건 유형별 통계 조회
 * GET /events/stores/{storeId}/stats
 */
export const getEventStats = async (storeId, { startDate, endDate } = {}) => {
  const params = {}
  if (startDate) params.startDate = startDate
  if (endDate) params.endDate = endDate

  const response = await api.get(`/events/stores/${storeId}/stats`, { params })
  return response.data.data
}

/**
 * 사건 타임라인/기록 조회
 * GET /events/stores/{storeId}
 */
export const getEventList = async (storeId, { type, startDate, endDate, lastEventId, size = 10 } = {}) => {
  const params = { size }
  if (type && type !== 'ALL') params.type = type
  if (startDate) params.startDate = startDate
  if (endDate) params.endDate = endDate
  if (lastEventId) params.lastEventId = lastEventId

  const response = await api.get(`/events/stores/${storeId}`, { params })
  return response.data.data
}

/**
 * 품목 대조 결과 조회 (MISMATCH 사건용)
 * GET /events/{eventId}/mismatch
 */
export const getMismatchDetail = async (eventId) => {
  const response = await api.get(`/events/${eventId}/mismatch`)
  return response.data
}
