import api from '@/shared/api/client'

/**
 * 영상 기록 통계 조회
 * GET /videos/stores/{storeId}/stats
 */
export const getRecordsStats = async (storeId, { startDate, endDate } = {}) => {
  const params = {}
  if (startDate) params.startDate = startDate
  if (endDate) params.endDate = endDate

  const response = await api.get(`/videos/stores/${storeId}/stats`, { params })
  return response.data.data
}

/**
 * 영상 기록 조회
 * GET /videos/stores/{storeId}
 */
export const getRecordsList = async (storeId, { type, startDate, endDate, lastVideoId, size = 10 } = {}) => {
  const params = { size }
  if (type && type !== 'ALL') params.type = type
  if (startDate) params.startDate = startDate
  if (endDate) params.endDate = endDate
  if (lastVideoId) params.lastVideoId = lastVideoId

  const response = await api.get(`/videos/stores/${storeId}`, { params })
  return response.data.data
}

/**
 * 영상 기록 상세 조회
 * GET /videos/{videoId}
 */
export const getVideoDetail = async (videoId) => {
  const response = await api.get(`/videos/${videoId}`)
  return response.data.data
}
