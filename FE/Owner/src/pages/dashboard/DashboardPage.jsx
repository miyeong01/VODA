import { useState, useEffect, useRef, useCallback } from 'react';
import { Header } from '@/widgets/header';
import { Sidebar } from '@/widgets/sidebar';
import { CameraTab, CameraCard } from '@/shared/ui';
import { CallControls } from '@/widgets/call-controls';
import { useCallStore, useBidirectionalStore } from '@/features/voice-call';
import { useVideoStream } from '@/features/video-stream';
import './DashboardPage.css';

function VideoElement({ streamManager }) {
  const videoRef = useRef(null);

  useEffect(() => {
    if (streamManager && videoRef.current) {
      streamManager.addVideoElement(videoRef.current);
    }
  }, [streamManager]);

  return <video ref={videoRef} autoPlay playsInline muted />;
}

function DashboardPage() {
  const [activeTab, setActiveTab] = useState('all');

  // WebRTC 영상 스트리밍
  const { subscribers, isConnected, error } = useVideoStream('store_105');

  // 통화 상태 관리 (단방향 + 양방향)
  const isInCallUnidirectional = useCallStore((state) => state.isInCall);
  const isInCallBidirectional = useBidirectionalStore((state) => state.isInCall);
  const isInCall = isInCallUnidirectional || isInCallBidirectional; // 둘 중 하나라도 통화 중이면 표시

  const eventId = useBidirectionalStore((state) => state.eventId) || useCallStore((state) => state.eventId);

  // 단방향/양방향 통화 제어
  const startCall = useCallStore((state) => state.startCall);
  const endUnidirectionalCall = useCallStore((state) => state.endCall);
  const endBidirectionalCall = useBidirectionalStore((state) => state.endCall);

  // 통화 종료 핸들러 (양방향 우선) - useCallback으로 메모이제이션
  const handleEndCall = useCallback(() => {
    if (isInCallBidirectional) {
      endBidirectionalCall();
    } else if (isInCallUnidirectional) {
      endUnidirectionalCall();
    }
  }, [isInCallBidirectional, isInCallUnidirectional, endBidirectionalCall, endUnidirectionalCall]);

  // 개발 모드: 브라우저 콘솔에서 테스트 함수 노출
  useEffect(() => {
    if (import.meta.env.DEV) {
      window.testCall = {
        start: () => startCall({ callType: 'customer-request' }),
        startWithEvent: (eventId) => startCall({ eventId, callType: 'theft-detection' }),
        end: handleEndCall,
      };
      console.log('통화 테스트: window.testCall.start() / .end()');
    }

    return () => {
      if (import.meta.env.DEV) {
        delete window.testCall;
      }
    };
  }, [startCall, handleEndCall]);

  // 탭 목록 (전체 + 각 카메라)
  const tabs = [
    { id: 'all', label: '전체' },
    ...subscribers.map((sub, idx) => ({
      id: `camera${idx}`,
      label: sub.name || `카메라 ${idx + 1}`,
    })),
  ];

  // 탭 필터링
  const filteredSubscribers =
    activeTab === 'all'
      ? subscribers
      : subscribers.filter((_, idx) => `camera${idx}` === activeTab);

  return (
    <div className="dashboard-layout">
      <Header />
      <Sidebar />

      <main className="dashboard-content">
        {/* 카메라 탭 */}
        <div className="camera-tabs">
          {tabs.map((tab) => (
            <CameraTab
              key={tab.id}
              label={tab.label}
              isActive={activeTab === tab.id}
              onClick={() => setActiveTab(tab.id)}
            />
          ))}
        </div>

        {/* 연결 상태 표시 */}
        {error && <div className="stream-error">연결 오류: {error}</div>}

        {/* 카메라 카드 목록 */}
        <div className="camera-grid">
          {filteredSubscribers.length === 0 ? (
            <div className="stream-loading">
              {isConnected ? '스트림 대기 중...' : '연결 중...'}
            </div>
          ) : (
            filteredSubscribers.map((sub) => (
              <CameraCard
                key={sub.streamManager.stream.streamId}
                name={sub.name}
                status={isConnected ? '정상 작동 중' : '연결 중'}
                isOnline={isConnected}
              >
                <VideoElement streamManager={sub.streamManager} />
              </CameraCard>
            ))
          )}
        </div>

        {/* 통화 컨트롤 (통화 중일 때만 표시) */}
        {isInCall && (
          <div className="call-controls-overlay">
            <CallControls
              eventId={eventId}
              onVideoClick={() => {
                console.log('비디오 보기:', eventId);
              }}
            />
          </div>
        )}
      </main>
    </div>
  );
}

export default DashboardPage;
