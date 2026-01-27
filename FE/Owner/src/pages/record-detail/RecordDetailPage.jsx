import { useMemo } from 'react'
import { useParams, useNavigate, useLocation } from 'react-router-dom'
import { Header } from '@/widgets/header'
import { Sidebar } from '@/widgets/sidebar'
import { VideoPlayer } from '@/widgets/video-player'
import { useVideoDetail } from '@/features/records'
import { formatDateDisplay } from '@/shared/lib'
import './RecordDetailPage.css'

// 이벤트 타입별 색상
const getEventColor = (category) => {
  switch (category) {
    case 'THEFT':
      return '#ef4444'
    case 'MISMATCH':
      return '#f59e0b'
    default:
      return '#6b7280'
  }
}

// API category → 한글 라벨
const categoryToLabel = {
  THEFT: '절도 의심',
  NORMAL: '일반',
  MISMATCH: '미결제 의심',
}

// API category → VideoPlayer marker type
const categoryToType = {
  THEFT: 'theft',
  MISMATCH: 'mismatch',
  NORMAL: 'normal',
}

// 지속시간 포맷 (초 → "N분" 또는 "N시간 M분")
const formatDuration = (seconds) => {
  if (!seconds) return ''
  if (seconds < 60) return `${seconds}초`
  const totalMinutes = Math.floor(seconds / 60)
  if (totalMinutes < 60) return `${totalMinutes}분`
  const hours = Math.floor(totalMinutes / 60)
  const mins = totalMinutes % 60
  return mins > 0 ? `${hours}시간 ${mins}분` : `${hours}시간`
}

// 시간 차이 계산 (초 단위)
const getTimeDiffInSeconds = (startDateTime, eventDateTime) => {
  const start = new Date(startDateTime).getTime()
  const event = new Date(eventDateTime).getTime()
  return Math.max(0, Math.floor((event - start) / 1000))
}

// 시간 포맷 (MM:SS)
const formatTimeMMSS = (seconds) => {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
}

function RecordDetailPage() {
  const { videoId } = useParams()
  const navigate = useNavigate()
  const location = useLocation()

  // RecordsPage에서 전달받은 record 데이터 (state로 전달)
  const stateRecord = location.state?.record

  // API로 영상 상세 조회 (events 포함)
  const { data: videoDetail, isLoading, isError } = useVideoDetail(videoId)

  // events 배열을 timePoints 형식으로 변환
  const timePoints = useMemo(() => {
    if (!videoDetail?.events || !videoDetail.videoStartDateTime) return []

    return videoDetail.events
      .filter((event) => event.category !== 'LONGTERM')
      .map((event) => ({
        time: getTimeDiffInSeconds(videoDetail.videoStartDateTime, event.startDateTime),
        label: categoryToLabel[event.category] || event.category,
        type: categoryToType[event.category] || 'normal',
        eventId: event.eventId,
        category: event.category,
      }))
  }, [videoDetail])

  // 감지된 사건 목록 (LONGTERM 제외)
  const events = useMemo(() => {
    if (!videoDetail?.events) return []
    return videoDetail.events.filter((event) => event.category !== 'LONGTERM')
  }, [videoDetail])

  const handleBack = () => {
    navigate('/records')
  }

  const handleDownload = () => {
    const url = videoDetail?.videoUrl || stateRecord?.videoUrl
    if (url) {
      window.open(url, '_blank')
    }
  }

  // 사건 상세보기로 이동
  const handleEventClick = (eventId) => {
    navigate(`/events/${eventId}`)
  }

  // 로딩 중
  if (isLoading && !stateRecord) {
    return (
      <div className="record-detail-page">
        <Header />
        <Sidebar />
        <main className="record-detail-content">
          <div className="record-detail-loading">로딩 중...</div>
        </main>
      </div>
    )
  }

  // state도 없고 API도 실패한 경우
  if (!stateRecord && (isError || !videoDetail)) {
    return (
      <div className="record-detail-page">
        <Header />
        <Sidebar />
        <main className="record-detail-content">
          <div className="record-detail-error">
            <p>영상 정보를 불러올 수 없습니다.</p>
            <button className="btn-back" onClick={handleBack}>
              목록으로 돌아가기
            </button>
          </div>
        </main>
      </div>
    )
  }

  // 표시용 데이터 (API 우선, 없으면 state)
  const videoUrl = videoDetail?.videoUrl || stateRecord?.videoUrl
  const timestamp = formatDateDisplay(videoDetail?.videoStartDateTime || stateRecord?.startDateTime)
  const duration = formatDuration(videoDetail?.duration || stateRecord?.durationSeconds)
  const timeRange = stateRecord?.timeRange || ''

  // 카테고리 목록 (API events에서 추출 또는 state에서)
  const categories = events.length > 0
    ? [...new Set(events.map((e) => e.category))]
    : stateRecord?.categories || []

  return (
    <div className="record-detail-page">
      <Header />
      <Sidebar />

      <main className="record-detail-content">
        {/* 뒤로 가기 버튼 */}
        <button className="btn-back-link" onClick={handleBack}>
          <i className="fa-solid fa-arrow-left"></i>
          <span>목록으로</span>
        </button>

        {/* 영상 정보 카드 */}
        <div className="record-info-card">
          <div className="record-header">
            <div className="record-meta">
              <span className="record-timestamp">{timestamp}</span>
              {timeRange && <span className="record-time-range">{timeRange}</span>}
              {duration && <span className="record-duration">{duration}</span>}
            </div>
          </div>

          {/* 감지된 사건 유형 태그들 */}
          {categories.length > 0 ? (
            <div className="record-categories">
              <span className="categories-label">감지된 사건:</span>
              <div className="categories-tags">
                {categories.map((category, idx) => (
                  <span
                    key={idx}
                    className="category-badge"
                    style={{ backgroundColor: getEventColor(category) }}
                  >
                    {categoryToLabel[category] || category}
                  </span>
                ))}
              </div>
            </div>
          ) : (
            <div className="record-categories">
              <span className="categories-label">사건 없음</span>
              <span
                className="category-badge"
                style={{ backgroundColor: '#6b7280' }}
              >
                일반
              </span>
            </div>
          )}
        </div>

        {/* 비디오 플레이어 영역 */}
        <div className="video-section">
          <div className="video-container">
            <VideoPlayer
              src={videoUrl}
              timePoints={timePoints}
            />

            {/* 다운로드 버튼 */}
            <div className="video-actions">
              <button className="btn-download" onClick={handleDownload}>
                영상 다운로드
              </button>
            </div>
          </div>
        </div>

        {/* 사건 목록 섹션 */}
        {events.length > 0 && (
          <div className="events-section">
            <h3 className="events-title">감지된 사건</h3>
            <div className="events-list">
              {events.map((event) => {
                const eventTime = getTimeDiffInSeconds(videoDetail.videoStartDateTime, event.startDateTime)
                return (
                  <button
                    key={event.eventId}
                    className="event-item"
                    onClick={() => handleEventClick(event.eventId)}
                  >
                    <span
                      className="event-item-badge"
                      style={{ backgroundColor: getEventColor(event.category) }}
                    >
                      {categoryToLabel[event.category] || event.category}
                    </span>
                    <span className="event-item-time">
                      {formatTimeMMSS(eventTime)}
                    </span>
                    <span className="event-item-arrow">
                      <i className="fa-solid fa-chevron-right"></i>
                    </span>
                  </button>
                )
              })}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default RecordDetailPage
