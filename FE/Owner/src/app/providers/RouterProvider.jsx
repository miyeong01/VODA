import { useState, useCallback } from 'react';
import { BrowserRouter, useLocation } from 'react-router-dom';
import { AppRoutes } from '../routes';
import { Header } from '@/widgets/header';
import { Sidebar } from '@/widgets/sidebar';
import CallRequestModal from '@/widgets/call-request-modal/CallRequestModal';
import { useWebSocket } from '@/features/voice-call/api/useWebSocket';
import { useBidirectionalCall } from '@/features/voice-call/hooks/useBidirectionalCall';

// 실제 로직을 담당할 내부 컴포넌트 분리
function RouterContent() {
  const location = useLocation(); // 현재 주소 가져오기
  const fullPagePaths = ['/login', '/signup'];
  const isFullPage = fullPagePaths.includes(location.pathname);

  // 통화 요청 모달 상태
  const [callRequest, setCallRequest] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // 양방향 통화 훅
  const { connect, disconnect } = useBidirectionalCall();

  // WebSocket 통화 요청 핸들러
  const handleCallRequest = useCallback((request) => {
    console.log('[RouterProvider] 통화 요청 수신:', request);
    setCallRequest(request);
    setIsModalOpen(true);
  }, []);

  // WebSocket 상태 변경 핸들러
  const handleCallStatus = useCallback((status) => {
    console.log('[RouterProvider] 통화 상태 변경:', status);
    // TODO: 통화 상태에 따른 처리
  }, []);

  // WebSocket 연결
  useWebSocket(handleCallRequest, handleCallStatus);

  // 통화 수락
  const handleAccept = useCallback(async () => {
    try {
      if (!callRequest) return;

      console.log('[RouterProvider] 통화 수락:', callRequest);

      // 양방향 통화 연결
      await connect({
        sessionId: callRequest.sessionId || callRequest.callId,
        role: 'OWNER',
        eventId: callRequest.eventId || null,
        callType: 'customer-request',
        cameraId: callRequest.cameraId || null,
      });

      setIsModalOpen(false);
      setCallRequest(null);
    } catch (error) {
      console.error('[RouterProvider] 통화 연결 실패:', error);
      alert('통화 연결에 실패했습니다.');
    }
  }, [callRequest, connect]);

  // 통화 거절
  const handleReject = useCallback(() => {
    console.log('[RouterProvider] 통화 거절');
    setIsModalOpen(false);
    setCallRequest(null);
    // TODO: 서버에 거절 통보 (POST /api/call/reject)
  }, []);

  return (
    <>
      {/* 로그인 페이지가 아닐 때만 헤더와 사이드바를 렌더링 */}
      {!isFullPage && <Header />}
      {!isFullPage && <Sidebar />}

      {/* 페이지 알맹이 */}
      <AppRoutes />

      {/* 통화 요청 모달 (전역) */}
      <CallRequestModal
        isOpen={isModalOpen}
        onAccept={handleAccept}
        onReject={handleReject}
      />
    </>
  );
}

export function RouterProvider() {
  return (
    <BrowserRouter>
      <RouterContent />
    </BrowserRouter>
  );
}