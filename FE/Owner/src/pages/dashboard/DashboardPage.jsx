import { useState, useEffect, useRef, useCallback } from 'react';
import { Header } from '@/widgets/header';
import { Sidebar } from '@/widgets/sidebar';
import { CameraTab, CameraCard } from '@/shared/ui';
import { useCallStore, useBidirectionalStore } from '@/features/voice-call';
import { useVideoStream } from '@/features/video-stream';
import { useGetCameraList } from '@/features/camera';
import { useCurrentStore } from '@/features/store';
import './DashboardPage.css';

function VideoElement({ streamManager }) {
  const videoRef = useRef(null);

  useEffect(() => {
    if (streamManager && videoRef.current) {
      streamManager.addVideoElement(videoRef.current);
    }
  }, [streamManager]);

  return (
    <video
      ref={videoRef}
      autoPlay
      playsInline
      muted
      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
    />
  );
}

function DashboardPage() {
  const [activeTab, setActiveTab] = useState('all');

  // 선택된 매장 정보 (storeId, sessionId 포함)
  const { currentStore } = useCurrentStore();
  const { data: cameras = [] } = useGetCameraList(currentStore?.storeId);

  // WebRTC 영상 스트리밍 (동적 sessionId 사용)
  const { subscribers, isConnected } = useVideoStream(currentStore?.sessionId);

  // 등록된 카메라와 스트림 매칭 함수
  const findMatchingStream = useCallback((camera) => {
    // Publisher는 role 기반 이름(KIOSK, MAIN_HALL)을 전송하므로 role로 매칭
    console.log('[매칭] camera.role:', camera.role, '/ subscribers:', subscribers.map(s => s.name));
    return subscribers.find((sub) => sub.name === camera.role);
  }, [subscribers]);

  // 통화 상태 관리 (단방향 + 양방향)
  const isInCallUnidirectional = useCallStore((state) => state.isInCall);
  const isInCallBidirectional = useBidirectionalStore((state) => state.isInCall);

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

  // 탭 목록 (전체 + 등록된 카메라)
  const tabs = [
    { id: 'all', label: '전체' },
    ...cameras.map((camera) => ({
      id: `camera-${camera.cameraId}`,
      label: camera.customName,
    })),
  ];

  // 탭 필터링 (등록된 카메라 기준)
  const filteredCameras =
    activeTab === 'all'
      ? cameras
      : cameras.filter((camera) => `camera-${camera.cameraId}` === activeTab);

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

        {/* 카메라 카드 목록 */}
        <div className="camera-grid">
          {filteredCameras.length === 0 ? (
            <div className="stream-loading">
              {cameras.length === 0
                ? '등록된 카메라가 없습니다. 설정에서 카메라를 등록해주세요.'
                : '카메라를 선택해주세요.'}
            </div>
          ) : (
            filteredCameras.map((camera) => {
              const stream = findMatchingStream(camera);
              const hasStream = !!stream;

              return (
                <CameraCard
                  key={camera.cameraId}
                  name={camera.customName}
                  status={hasStream ? '수신 중' : '대기 중'}
                  isOnline={hasStream}
                >
                  {hasStream ? (
                    <VideoElement streamManager={stream.streamManager} />
                  ) : (
                    <div className="stream-placeholder">
                      <span>{isConnected ? '📹 스트림 대기 중...' : '🔄 서버 연결 중...'}</span>
                    </div>
                  )}
                </CameraCard>
              );
            })
          )}
        </div>
      </main>
    </div>
  );
}

export default DashboardPage;
