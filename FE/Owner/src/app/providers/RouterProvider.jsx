import { useState, useCallback } from 'react';
import { BrowserRouter } from 'react-router-dom';
import { AppRoutes } from '../routes';
import { useAuthStore } from '@/features/auth/model/useAuthStore';
import CallRequestModal from '@/widgets/call-request-modal/CallRequestModal';
import { useWebSocket } from '@/features/voice-call/api/useWebSocket';
import { useBidirectionalCall } from '@/features/voice-call/hooks/useBidirectionalCall';

// 인증된 사용자 전용 WebSocket 연결 컴포넌트
function AuthenticatedWebSocket({ onCallRequest, onCallStatus }) {
  useWebSocket(onCallRequest, onCallStatus);
  return null;
}

// 실제 로직을 담당할 내부 컴포넌트 분리
function RouterContent() {
  // 인증 상태 확인
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  // 🔍 디버깅: 인증 상태 확인
  console.log('[RouterProvider] 인증 상태:', isAuthenticated);

  // 통화 요청 모달 상태
  const [callRequest, setCallRequest] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // 양방향 통화 훅 (connect 함수만 사용, 자동 연결 없음)
  const { connect } = useBidirectionalCall();

  // WebSocket 통화 요청 핸들러
  const handleCallRequest = useCallback((request) => {
    console.log('[RouterProvider] 통화 요청 수신:', request);
    setCallRequest(request);
    setIsModalOpen(true);
  }, []);

  // WebSocket 상태 변경 핸들러
  const handleCallStatus = useCallback((status) => {
    console.log('[RouterProvider] 통화 상태 변경:', status);
  }, []);

  // 통화 수락
  const handleAccept = useCallback(async () => {
    try {
      if (!callRequest) return;

      console.log('[RouterProvider] 통화 수락:', callRequest);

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
  }, []);

  // 🔍 디버깅: 웹소켓 연결 시도 여부
  console.log('[RouterProvider] 웹소켓 연결 조건:', { isAuthenticated });

  return (
    <>
      {/* 인증된 사용자만 WebSocket 연결 */}
      {isAuthenticated && (
        <AuthenticatedWebSocket
          onCallRequest={handleCallRequest}
          onCallStatus={handleCallStatus}
        />
      )}

      {/* 페이지 알맹이 */}
      <AppRoutes />

      {/* 통화 요청 모달 (인증된 사용자만) */}
      {isAuthenticated && (
        <CallRequestModal
          isOpen={isModalOpen}
          onAccept={handleAccept}
          onReject={handleReject}
        />
      )}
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
