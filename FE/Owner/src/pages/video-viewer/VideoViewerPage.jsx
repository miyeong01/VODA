import { useState, useMemo } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import { Header } from '@/widgets/header';
import { Sidebar } from '@/widgets/sidebar';
import { VideoPlayer } from '@/widgets/video-player';
import { PaymentDetailModal } from '@/widgets/payment-detail-modal';
import { useEventDetail } from '@/features/event';
import { formatDateDisplay } from '@/shared/lib';
import './VideoViewerPage.css';

// 이벤트 타입별 색상
const getEventColor = (type) => {
  switch (type) {
    case 'theft':
      return '#ef4444';
    case 'mismatch':
      return '#3b82f6';
    default:
      return '#6b7280';
  }
};

// 카메라 역할 → 탭 라벨
const cameraTabLabels = {
  MAIN_HALL: 'Hall 카메라',
  KIOSK: 'Kiosk 카메라',
};

// 카메라 역할 → 비디오 헤더 라벨
const cameraHeaderLabels = {
  MAIN_HALL: 'HALL 카메라',
  KIOSK: 'KIOSK 카메라',
};

function VideoViewerPage() {
  const { eventId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();

  // 카메라 탭 상태 ('all' | 'HALL' | 'KIOSK')
  const [selectedCamera, setSelectedCamera] = useState('all');

  // 결제 내역 모달 상태
  const [isPaymentModalOpen, setIsPaymentModalOpen] = useState(false);

  // 항상 API 호출 (더미 데이터 사용 안 함)
  const { data: eventInfo, isLoading, isError } = useEventDetail(eventId);

  // videos 배열 추출
  const videos = useMemo(() => {
    if (!eventInfo) return [];

    // API 데이터에서 videos 배열 추출
    if (eventInfo.videos && eventInfo.videos.length > 0) {
      return eventInfo.videos;
    }
    // API 데이터의 단일 clipUrl
    if (eventInfo.clipUrl) {
      return [{ cameraRole: 'MAIN_HALL', clipUrl: eventInfo.clipUrl }];
    }
    return [];
  }, [eventInfo]);

  // 선택된 탭에 따라 영상 필터링
  const filteredVideos = useMemo(() => {
    if (selectedCamera === 'all') {
      return videos;
    }
    return videos.filter((v) => v.cameraRole === selectedCamera);
  }, [videos, selectedCamera]);

  // API 로딩 중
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

  // API 실패
  if (isError || !eventInfo) {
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

  // 이벤트 타입 변환
  const eventType =
    eventInfo.category === 'THEFT' ? 'theft' :
      eventInfo.category === 'MISMATCH' ? 'mismatch' : 'normal';

  const eventLabel =
    eventInfo.category === 'THEFT' ? '절도 의심' :
      eventInfo.category === 'MISMATCH' ? '미결제 의심' : '일반';

  const timestamp = formatDateDisplay(eventInfo.startDateTime);
  const aiMessage = eventInfo.aiMessage;
  const errorCheck = eventInfo.errorCheck;
  const errorComment = eventInfo.errorComment;

  // 다운로드 핸들러
  const handleDownload = (clipUrl) => {
    if (clipUrl) {
      window.open(clipUrl, '_blank');
    }
  };

  return (
    <div className="video-viewer-page">
      <Header />
      <Sidebar />

      <main className="video-viewer-content">
        {/* 이벤트 정보 영역 */}
        <div className="event-info-wrapper">
          {/* 뒤로가기 버튼 */}
          <button className="btn-back" onClick={() => navigate(-1)}>
            <i className="fa-solid fa-arrow-left"></i>
          </button>

          {/* 이벤트 정보 박스 */}
          <div className="event-info-box">
            {/* 이벤트 정보 헤더 */}
            <div className="event-info-header">
              <div className="event-meta">
                <span
                  className="event-badge"
                  style={{ backgroundColor: getEventColor(eventType) }}
                >
                  {eventLabel}
                </span>
                <span className="event-timestamp">
                  <i className="fa-regular fa-calendar"></i> {timestamp}
                </span>
              </div>
              {/* MISMATCH일 경우에만 결제 내역 버튼 표시 */}
              {eventType === 'mismatch' && (
                <button
                  className="btn-payment"
                  onClick={() => setIsPaymentModalOpen(true)}
                >
                  결제 내역
                </button>
              )}
            </div>

            {/* AI 메시지 */}
            <p className="event-ai-message">{aiMessage}</p>

            {/* 고객 오류신고 내용 */}
            {errorCheck && errorComment && (
              <div className="event-customer-comment">
                <span className="comment-label">
                  <i className="fa-solid fa-comment-dots"></i> 고객 메모
                </span>
                <p className="comment-content">{errorComment}</p>
              </div>
            )}
          </div>
        </div>

        {/* 카메라 탭 - 영상이 2개 이상일 때만 표시 */}
        {videos.length > 1 && (
          <div className="camera-tabs">
            <button
              className={`camera-tab ${selectedCamera === 'all' ? 'active' : ''}`}
              onClick={() => setSelectedCamera('all')}
            >
              전체
            </button>
            {videos.map((video) => (
              <button
                key={video.cameraRole}
                className={`camera-tab ${selectedCamera === video.cameraRole ? 'active' : ''}`}
                onClick={() => setSelectedCamera(video.cameraRole)}
              >
                {cameraTabLabels[video.cameraRole] || video.cameraRole}
              </button>
            ))}
          </div>
        )}

        {/* 비디오 플레이어 영역 */}
        <div className="video-section">
          <div className={`video-stack ${filteredVideos.length === 1 ? 'single' : ''}`}>
            {filteredVideos.map((video) => (
              <div key={video.cameraRole} className="video-container">
                {/* 영상 헤더 - 여러 영상일 때만 표시 */}
                {videos.length > 1 && (
                  <div className="video-header">
                    <div className="video-info">
                      <span className="video-title">
                        {cameraHeaderLabels[video.cameraRole] || video.cameraRole}
                      </span>
                    </div>
                  </div>
                )}

                <VideoPlayer src={video.clipUrl} />

                {/* 다운로드 버튼 */}
                <div className="video-actions">
                  <button
                    className="btn-download"
                    onClick={() => handleDownload(video.clipUrl)}
                  >
                    영상 다운로드
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>

      {/* 결제 내역 모달 */}
      <PaymentDetailModal
        isOpen={isPaymentModalOpen}
        onClose={() => setIsPaymentModalOpen(false)}
        eventId={eventId}
      />
    </div>
  );
}

export default VideoViewerPage;
