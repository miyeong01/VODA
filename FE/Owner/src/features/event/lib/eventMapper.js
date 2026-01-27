import { formatTime, formatDateDisplay } from '@/shared/lib'

/**
 * API category → 프론트 type 매핑
 */
const categoryToType = {
  THEFT: 'theft',
  NORMAL: 'normal',
  MISMATCH: 'mismatch',
}

/**
 * 프론트 type → API type 매핑 (리스트 조회용)
 * 새 문서 기준: ALL, THEFT, MISMATCH, LONGTERM, NORMAL
 */
export const typeToApiType = {
  all: 'ALL',
  theft: 'THEFT',
  normal: 'NORMAL',
  mismatch: 'MISMATCH',
}

/**
 * API category → 한글 라벨
 */
const categoryToLabel = {
  THEFT: '절도 의심',
  NORMAL: '일반',
  MISMATCH: '미결제 의심',
}

/**
 * 지속시간 포맷 (초 → "N분" 또는 "N시간 M분")
 */
const formatDuration = (seconds) => {
  if (!seconds) return ''
  const totalMinutes = Math.floor(seconds / 60)
  if (totalMinutes < 60) return `${totalMinutes}분`
  const hours = Math.floor(totalMinutes / 60)
  const mins = totalMinutes % 60
  return mins > 0 ? `${hours}시간 ${mins}분` : `${hours}시간`
}

/**
 * 시작-종료 시간 범위 포맷
 */
const formatTimeRange = (startDateTime, endDateTime) => {
  if (!startDateTime) return ''

  const formatHHMM = (dateStr) => {
    const date = new Date(dateStr)
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    return `${hours}:${minutes}`
  }

  const startStr = formatHHMM(startDateTime)
  const endStr = endDateTime ? formatHHMM(endDateTime) : ''

  return endStr ? `${startStr} - ${endStr}` : startStr
}

/**
 * 이벤트 지속시간 계산 (startDateTime ~ endDateTime)
 */
const calculateEventDuration = (startDateTime, endDateTime) => {
  if (!startDateTime || !endDateTime) return ''
  const start = new Date(startDateTime)
  const end = new Date(endDateTime)
  const diffSeconds = Math.floor((end - start) / 1000)
  return formatDuration(diffSeconds)
}

/**
 * API 이벤트 → UI 이벤트 변환
 */
export const mapEventToUI = (event) => ({
  id: event.eventId,
  time: formatTime(event.startDateTime),
  date: formatDateDisplay(event.startDateTime),
  timeRange: formatTimeRange(event.startDateTime, event.endDateTime),
  type: categoryToType[event.category] || 'normal',
  title: categoryToLabel[event.category] || event.category,
  score: event.aiScore,
  aiMessage: event.aiMessage,
  duration: calculateEventDuration(event.startDateTime, event.endDateTime),
  thumbnail: event.clipUrl,
  videoId: event.videoId,
  videoUrl: event.videoUrl,
  videoStartDateTime: event.videoStartDateTime,
  startDateTime: event.startDateTime,
  endDateTime: event.endDateTime,
})

/**
 * API 통계 → 필터 버튼용 변환
 */
export const mapStatsToFilters = (stats, totalCount) => {
  // LONGTERM 카운트 제외
  const longtermStat = stats.find((s) => s.category === 'LONGTERM')
  const longtermCount = longtermStat ? longtermStat.count : 0
  const adjustedTotal = totalCount - longtermCount

  const filters = [
    { id: 'all', label: '전체', count: adjustedTotal },
  ]

  // UI 순서: 절도 의심, 미결제 의심, 일반 (LONGTERM 제외)
  const order = ['THEFT', 'MISMATCH', 'NORMAL']

  order.forEach((category) => {
    const stat = stats.find((s) => s.category === category)
    if (stat) {
      filters.push({
        id: categoryToType[category],
        label: stat.categoryName || categoryToLabel[category],
        count: stat.count,
      })
    }
  })

  return filters
}
