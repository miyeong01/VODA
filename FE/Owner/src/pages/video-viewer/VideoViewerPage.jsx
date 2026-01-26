import { useParams } from 'react-router-dom';
import { Header } from '@/widgets/header';
import { Sidebar } from '@/widgets/sidebar';
import { VideoPlayer } from '@/widgets/video-player';
import { useEventDetail } from '@/features/event';
import { formatDateDisplay } from '@/shared/lib';
import './VideoViewerPage.css';

// API category → 프론트 type 매핑
const categoryToType = {
  THEFT: 'theft',
  LONGTERM: 'longstay',
  NORMAL: 'normal',
  MISMATCH: 'mismatch',
};

// 이벤트 타입별 라벨
const categoryToLabel = {
  THEFT: '절도 의심',
  LONGTERM: '장기체류',
  NORMAL: '일반',
  MISMATCH: '미결제 의심',
};

// 이벤트 타입별 색상
const getEventColor = (type) => {
  switch (type) {
    case 'theft':
      return '#ef4444';
    case 'mismatch':
      return '#f59e0b';
    case 'longstay':
      return '#3b82f6';
    default:
      return '#6b7280';
  }
};

// 지속시간 포맷 (초 → "N분" 또는 "N시간 M분")
const formatDuration = (startOffset, endOffset) => {
  if (startOffset == null || endOffset == null) return '';
  const seconds = endOffset - startOffset;
  if (seconds < 60) return `${seconds}초`;
  const totalMinutes = Math.floor(seconds / 60);
  if (totalMinutes < 60) return `${totalMinutes}분`;
  const hours = Math.floor(totalMinutes / 60);
  const mins = totalMinutes % 60;
  return mins > 0 ? `${hours}시간 ${mins}분` : `${hours}시간`;
};

function VideoViewerPage() {
  const { eventId } = useParams();
  const { data: eventData, isLoading, isError } = useEventDetail(eventId);

  const handleDownload = () => {
    if (eventData?.videoUrl) {
      window.open(eventData.videoUrl, '_blank');
    }
  };

  if (isLoading) {
    return (
      <div className="video-viewer-page">
        <Header />
        <Sidebar />
        <main className="video-viewer-content">
          <div className="video-viewer-loading">로딩 중...</div>
        </main>
      </div>
    );
  }

  if (isError || !eventData) {
    return (
      <div className="video-viewer-page">
        <Header />
        <Sidebar />
        <main className="video-viewer-content">
          <div className="video-viewer-error">사건 정보를 불러올 수 없습니다.</div>
        </main>
      </div>
    );
  }

  const eventType = categoryToType[eventData.category] || 'normal';
  const eventLabel = categoryToLabel[eventData.category] || eventData.category;
  const duration = formatDuration(eventData.startOffset, eventData.endOffset);
  const timestamp = formatDateDisplay(eventData.createdAt);

  // 사건 구간 마커 (startOffset ~ endOffset)
  const timePoints = [
    { time: eventData.startOffset, label: '사건 시작', type: eventType },
    { time: eventData.endOffset, label: '사건 종료', type: eventType },
  ];

  return (
    <div className="video-viewer-page">
      <Header />
      <Sidebar />

      <main className="video-viewer-content">
        {/* 이벤트 정보 카드 */}
        <div className="event-info-card">
          <div className="event-header">
            <div className="event-meta">
              <span
                className="event-badge"
                style={{ backgroundColor: getEventColor(eventType) }}
              >
                {eventLabel}
              </span>
              {duration && <span className="event-duration">{duration}</span>}
              <span className="event-timestamp">{timestamp}</span>
            </div>
            <div className="event-score">
              <span>AI 점수: {eventData.aiScore}</span>
            </div>
          </div>

          <div className="event-summary">
            <p>{eventData.aiMessage}</p>
          </div>
        </div>

        {/* 비디오 플레이어 영역 */}
        <div className="video-section">
          <div className="video-container single">
            <VideoPlayer
              src={eventData.videoUrl}
              timePoints={timePoints}
              initialTime={eventData.startOffset}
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
  );
}

export default VideoViewerPage;