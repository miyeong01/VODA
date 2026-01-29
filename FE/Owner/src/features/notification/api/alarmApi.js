import api from '@/shared/api/client'

/**
 * 알림 목록 조회 (안 읽은 알림만)
 * GET /alarms
 */
export const getAlarmList = async (storeId, { lastAlarmId, size = 10 } = {}) => {
  const params = { storeId, size }
  if (lastAlarmId) params.lastAlarmId = lastAlarmId

  const response = await api.get('/alarms', { params })
  return response.data.data
}

/**
 * 안 읽은 알림 개수 조회
 * GET /alarms/unread-count
 */
export const getUnreadCount = async (storeId) => {
  const response = await api.get('/alarms/unread-count', {
    params: { storeId },
  })
  return response.data.data
}

/**
 * 알림 읽음 처리
 * PATCH /alarms/{alarmId}
 */
export const readAlarm = async (alarmId) => {
  const response = await api.patch(`/alarms/${alarmId}`)
  return response.data.data
}

/**
 * 전체 알림 읽음 처리
 * PATCH /alarms/read-all
 */
export const readAllAlarms = async (storeId) => {
  const response = await api.patch('/alarms/read-all', null, {
    params: { storeId },
  })
  return response.data
}
