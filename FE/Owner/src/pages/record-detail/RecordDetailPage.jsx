import { useParams, useNavigate, useLocation } from 'react-router-dom'
import { Header } from '@/widgets/header'
import { Sidebar } from '@/widgets/sidebar'
import { VideoPlayer } from '@/widgets/video-player'
import { formatDateDisplay } from '@/shared/lib'
import './RecordDetailPage.css'

// 이벤트 타입별 색상
const getEventColor = (category) => {
  switch (category) {
    case 'THEFT':
      return '#ef4444'
    case 'MISMATCH':
      return '#f59e0b'
    case 'LONGTERM':
      return '#3b82f6'
    default:
      return '#6b7280'
  }
}

// API category → 한글 라벨
const categoryToLabel = {
  THEFT: '절도 의심',
  LONGTERM: '장기체류',
  NORMAL: '일반',
  MISMATCH: '미결제 의심',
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

function RecordDetailPage() {
  const { videoId } = useParams()
  const navigate = useNavigate()
  const location = useLocation()

  // RecordsPage에서 전달받은 record 데이터 (state로 전달)
  const record = location.state?.record

  const handleBack = () => {
    navigate('/records')
  }

  const handleDownload = () => {
    if (record?.videoUrl) {
      window.open(record.videoUrl, '_blank')
    }
  }

  // state로 전달받은 데이터가 없는 경우 (직접 URL 접근)
  if (!record) {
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

  const timestamp = formatDateDisplay(record.startDateTime)
  const duration = formatDuration(record.durationSeconds)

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
              <span className="record-time-range">{record.timeRange}</span>
              {duration && <span className="record-duration">{duration}</span>}
            </div>
          </div>

          {/* 감지된 사건 유형 태그들 */}
          {record.categories && record.categories.length > 0 && (
            <div className="record-categories">
              <span className="categories-label">감지된 사건:</span>
              <div className="categories-tags">
                {record.categories.map((category, idx) => (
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
          )}
          {(!record.categories || record.categories.length === 0) && (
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
              src={record.videoUrl}
              initialTime={0}
            />

            {/* 다운로드 버튼 */}
            <div className="video-actions">
              <button className="btn-download" onClick={handleDownload}>
                영상 다운로드
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}

export default RecordDetailPage
