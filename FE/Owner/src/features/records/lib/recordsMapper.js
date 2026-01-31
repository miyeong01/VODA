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
 * 영상 기록: ALL, THEFT, MISMATCH, LONGTERM, NORMAL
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
 * categories 배열 → 대표 타입 결정
 * 우선순위: THEFT > MISMATCH > NORMAL
 */
const getPrimaryCategory = (categories) => {
  if (!categories || categories.length === 0) return 'NORMAL'

  const priority = ['THEFT', 'MISMATCH', 'NORMAL']
  for (const cat of priority) {
    if (categories.includes(cat)) return cat
  }
  return categories[0]
}

/**
 * categories 배열 → 한글 라벨 리스트 (LONGTERM 제외, 중복 제거, 우선순위 정렬)
 */
const categoriesToLabels = (categories) => {
  if (!categories || categories.length === 0) return ['일반']
  const filtered = categories.filter(cat => cat !== 'LONGTERM')
  if (filtered.length === 0) return ['일반']
  const unique = [...new Set(filtered)]
  const order = ['THEFT', 'MISMATCH', 'NORMAL']
  const sorted = unique.sort((a, b) => order.indexOf(a) - order.indexOf(b))
  return sorted.map(cat => categoryToLabel[cat] || cat)
}

/**
 * API 영상 기록 → UI 데이터 변환
 * 영상 기록 응답: { videoId, startDateTime, endDateTime, duration, categories, videoUrl }
 */
export const mapRecordToUI = (video) => {
  // LONGTERM 제외한 카테고리
  const filteredCategories = (video.categories || []).filter(cat => cat !== 'LONGTERM')
  const primaryCategory = getPrimaryCategory(filteredCategories)

  return {
    id: video.videoId,
    videoId: video.videoId,
    time: formatTime(video.startDateTime),
    date: formatDateDisplay(video.startDateTime),
    timeRange: formatTimeRange(video.startDateTime, video.endDateTime),
    type: categoryToType[primaryCategory] || 'normal',
    title: categoryToLabel[primaryCategory] || '일반',
    categories: filteredCategories,
    categoryLabels: categoriesToLabels(filteredCategories),
    duration: formatDuration(video.duration),
    durationSeconds: video.duration,
    videoUrl: video.videoUrl,
    startDateTime: video.startDateTime,
    endDateTime: video.endDateTime,
  }
}

/**
 * API 통계 → 필터 버튼용 변환 (NORMAL 포함)
 */
export const mapRecordsStatsToFilters = (stats, totalCount) => {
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
        label: categoryToLabel[category],
        count: stat.count,
      })
    }
  })

  return filters
}
