/**
 * 오늘 날짜 (YYYY-MM-DD)
 */
export const getToday = () => {
  const today = new Date()
  return today.toISOString().split('T')[0]
}

/**
 * N일 전 날짜 (YYYY-MM-DD)
 */
export const getDaysAgo = (days) => {
  const date = new Date()
  date.setDate(date.getDate() - days)
  return date.toISOString().split('T')[0]
}

/**
 * 날짜를 표시용 포맷으로 변환 (YYYY.MM.DD)
 */
export const formatDateDisplay = (date = new Date()) => {
  const d = typeof date === 'string' ? new Date(date) : date
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${year}.${month}.${day}`
}

/**
 * 시간 추출 (datetime → HH:mm)
 */
export const formatTime = (datetime) => {
  if (!datetime) return ''
  const date = new Date(datetime)
  return date.toLocaleTimeString('ko-KR', {
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  })
}

/**
 * Date 객체를 API용 포맷으로 변환 (YYYY-MM-DD)
 */
export const formatDateToApi = (date) => {
  if (!date) return null
  const d = typeof date === 'string' ? new Date(date) : date
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

/**
 * 알림 시간 포맷 (datetime → HH:mm)
 */
export const formatAlarmTime = (datetime) => {
  if (!datetime) return ''
  const date = new Date(datetime)
  // UTC → KST 변환 (9시간 추가)
  date.setHours(date.getHours() + 9)
  return date.toLocaleTimeString('ko-KR', {
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  })
}

/**
 * 알림 날짜 포맷 (datetime → M월 D일)
 */
export const formatAlarmDate = (datetime) => {
  if (!datetime) return ''
  const date = new Date(datetime)
  // UTC → KST 변환 (9시간 추가)
  date.setHours(date.getHours() + 9)
  const month = date.getMonth() + 1
  const day = date.getDate()
  return `${month}월 ${day}일`
}
