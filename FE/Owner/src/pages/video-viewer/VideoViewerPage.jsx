import { useParams, useLocation } from 'react-router-dom';
import { Header } from '@/widgets/header';
import { Sidebar } from '@/widgets/sidebar';
import { VideoPlayer } from '@/widgets/video-player';
import { useEventDetail } from '@/features/event';
import { formatDateDisplay } from '@/shared/lib';
import './VideoViewerPage.css';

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

function VideoViewerPage() {
  const { eventId } = useParams();
  const location = useLocation();

  // 타임라인에서 전달받은 event 데이터 (state로 전달)
  const stateEvent = location.state?.event;

  // state가 없을 때만 API 호출
  const { data: apiEventData, isLoading, isError } = useEventDetail(eventId);

  // state 데이터 우선 사용, 없으면 API 데이터
  const eventData = stateEvent || apiEventData;

  const handleDownload = () => {
    if (eventData?.videoUrl) {
      window.open(eventData.videoUrl, '_blank');
    }
  };

  // state가 없고 API 로딩 중일 때
  if (!stateEvent && isLoading) {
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

  // state도 없고 API도 실패했을 때
  if (!stateEvent && (isError || !apiEventData)) {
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

  // state에서 온 데이터는 이미 변환됨, API 데이터는 변환 필요
  const eventType = stateEvent ? stateEvent.type : (eventData.category === 'THEFT' ? 'theft' : eventData.category === 'LONGTERM' ? 'longstay' : eventData.category === 'MISMATCH' ? 'mismatch' : 'normal');
  const eventLabel = stateEvent ? stateEvent.title : (eventData.category === 'THEFT' ? '절도 의심' : eventData.category === 'LONGTERM' ? '장기체류' : eventData.category === 'MISMATCH' ? '미결제 의심' : '일반');
  const duration = stateEvent ? stateEvent.duration : '';
  const timestamp = stateEvent ? stateEvent.date : formatDateDisplay(eventData.createdAt);
  const aiScore = stateEvent ? stateEvent.score : eventData.aiScore;
  const aiMessage = stateEvent ? stateEvent.aiMessage : eventData.aiMessage;

  // 사건 구간 마커 - state에서는 offset 정보가 없으므로 빈 배열
  const timePoints = apiEventData ? [
    { time: apiEventData.startOffset, label: '사건 시작', type: eventType },
    { time: apiEventData.endOffset, label: '사건 종료', type: eventType },
  ] : [];

  const initialTime = apiEventData?.startOffset || 0;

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
              <span>AI 점수: {aiScore}</span>
            </div>
          </div>

          <div className="event-summary">
            <p>{aiMessage}</p>
          </div>
        </div>

        {/* 비디오 플레이어 영역 */}
        <div className="video-section">
          <div className="video-container single">
            <VideoPlayer
              src={eventData.videoUrl}
              timePoints={timePoints}
              initialTime={initialTime}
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