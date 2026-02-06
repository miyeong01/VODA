import { useState, useCallback } from 'react';
import { BrowserRouter, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { AppRoutes } from '../routes';
import { useAuthStore, useTokenValidator } from '@/features/auth';
import { useCurrentStore } from '@/features/store';
import CallRequestModal from '@/widgets/call-request-modal/CallRequestModal';
import AlertDetectionModal from '@/widgets/alert-detection-modal/AlertDetectionModal';
import { CallControls } from '@/widgets/call-controls';
import { useWebSocket } from '@/features/voice-call/api/useWebSocket';
import { useBidirectionalCall } from '@/features/voice-call/hooks/useBidirectionalCall';
import { useBidirectionalStore } from '@/features/voice-call';
import { acceptCall, rejectCall } from '@/features/voice-call/api/callApi';

// 인증된 사용자 전용 WebSocket 연결 컴포넌트
function AuthenticatedWebSocket({ onCallRequest, onCallStatus, onNotification }) {
  const { currentStore } = useCurrentStore();
  useWebSocket(currentStore?.storeId, onCallRequest, onCallStatus, onNotification);
  return null;
}

// 실제 로직을 담당할 내부 컴포넌트 분리
function RouterContent() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { currentStore } = useCurrentStore();

  // 토큰 유효성 검증 (앱 시작 시 1회)
  const { isValidating } = useTokenValidator();

  // 인증 상태 확인
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  // 통화 요청 모달 상태
  const [callRequest, setCallRequest] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // 알림 모달 상태 (THEFT, MISMATCH)
  const [alertNotification, setAlertNotification] = useState(null);
  const [isAlertModalOpen, setIsAlertModalOpen] = useState(false);

  // 양방향 통화 상태
  const isInCall = useBidirectionalStore((state) => state.isInCall);
  const eventId = useBidirectionalStore((state) => state.eventId);

  // 양방향 통화 훅
  const { connect, disconnect } = useBidirectionalCall();

  // WebSocket 통화 요청 핸들러
  const handleCallRequest = useCallback((request) => {
    console.log('[RouterProvider] 통화 요청 수신:', request);
    setCallRequest(request);
    setIsModalOpen(true);
  }, []);

  // WebSocket 상태 변경 핸들러
  const handleCallStatus = useCallback(async (status) => {
    console.log('[RouterProvider] 통화 상태 변경:', status);

    // 상대방이 통화를 종료한 경우
    if (status.type === 'CALL_ENDED') {
      console.log('[RouterProvider] 상대방이 통화 종료, WebRTC 연결 해제');
      try {
        // 백엔드 API 호출 생략 (skipApiCall = true)
        await disconnect(true);
      } catch (error) {
        console.error('[RouterProvider] 통화 종료 처리 실패:', error);
      }
    }
  }, [disconnect]);

  // 통화 수락
  const handleAccept = useCallback(async () => {
    try {
      if (!callRequest) return;

      console.log('[RouterProvider] 🔔 통화 수락:', callRequest);
      console.log('[RouterProvider] 📋 callRequest.data:', callRequest.data);
      console.log('[RouterProvider] 🆔 callRequest.sessionId:', callRequest.sessionId);
      console.log('[RouterProvider] 🆔 callRequest.data?.sessionId:', callRequest.data?.sessionId);

      // 🆕 1. 백엔드에 수락 API 호출
      const callId = callRequest.callId || callRequest.data?.callId;
      console.log('[RouterProvider] acceptCall API 호출 - callId:', callId);
      await acceptCall(callId);
      console.log('[RouterProvider] acceptCall API 완료');

      // 🆕 2. WebRTC 연결
      const sessionIdToUse = callRequest.data?.sessionId || callRequest.sessionId;
      console.log('[RouterProvider] ✅ 사용할 sessionId:', sessionIdToUse);
      console.log('[RouterProvider] ✅ 사용할 callId:', callId);

      await connect({
        sessionId: sessionIdToUse,
        role: 'OWNER',
        callId: callId,
        eventId: callRequest.eventId || null,
        callType: 'customer-request',
        cameraId: callRequest.cameraId || null,
      });

      setIsModalOpen(false);
      setCallRequest(null);
    } catch (error) {
      console.error('[RouterProvider] 통화 연결 실패:', error);

      // 마이크 권한 에러
      if (error.name === 'MICROPHONE_PERMISSION_DENIED') {
        alert('⚠️ 마이크 권한이 필요합니다.\n\n브라우저 주소창 왼쪽의 자물쇠 아이콘을 클릭하고\n마이크 권한을 "허용"으로 변경한 후 다시 시도해주세요.');
      } else {
        alert('통화 연결에 실패했습니다.\n' + (error.message || '알 수 없는 오류'));
      }
    }
  }, [callRequest, connect]);

  // 통화 거절
  const handleReject = useCallback(async () => {
    try {
      if (!callRequest) return;

      console.log('[RouterProvider] 통화 거절:', callRequest);

      // 🆕 백엔드에 거절 API 호출
      const callId = callRequest.callId || callRequest.data?.callId;
      console.log('[RouterProvider] rejectCall API 호출 - callId:', callId);
      await rejectCall(callId);
      console.log('[RouterProvider] rejectCall API 완료');

      setIsModalOpen(false);
      setCallRequest(null);
    } catch (error) {
      console.error('[RouterProvider] 통화 거절 실패:', error);
      setIsModalOpen(false);
      setCallRequest(null);
    }
  }, [callRequest]);

  // 알림 핸들러 (조건부 리턴 전에 정의해야 함)
  const [lastEventId, setLastEventId] = useState(null);
  const [lastEventTime, setLastEventTime] = useState(0);

  const handleNotification = useCallback((notification) => {
    console.log('[RouterProvider] 🚨 알림 수신:', notification);

    const now = Date.now();
    const isDuplicate = notification.eventId === lastEventId && (now - lastEventTime) < 10000; // 10초로 변경
    const hasClipUrl = !!notification.clipUrl;

    // 중복 알림이고 clipUrl이 있는 경우 = 두 번째 알림 (조용히 업데이트)
    if (isDuplicate && hasClipUrl) {
      console.log('[RouterProvider] 🔇 clipUrl 업데이트 (조용히):', notification.eventId);

      // React Query 캐시만 업데이트 (모달 표시 안 함)
      if (currentStore?.storeId) {
        queryClient.invalidateQueries({ queryKey: ['alarmList', currentStore.storeId] });
        queryClient.invalidateQueries({ queryKey: ['unreadCount', currentStore.storeId] });
        queryClient.invalidateQueries({
          queryKey: ['eventList', currentStore.storeId],
          exact: false
        });
        queryClient.invalidateQueries({ queryKey: ['eventStats', currentStore.storeId] });
        console.log('[RouterProvider] ✅ 이벤트 목록 및 통계 갱신 요청 (조용히)');
      }
      return; // 모달 표시하지 않고 종료
    }

    // 완전 중복 (clipUrl도 없음) = 무시
    if (isDuplicate && !hasClipUrl) {
      console.log('[RouterProvider] ⚠️ 중복 알림 무시:', notification.eventId);
      return;
    }

    // 정상 알림: React Query 캐시 업데이트
    if (currentStore?.storeId) {
      queryClient.invalidateQueries({ queryKey: ['alarmList', currentStore.storeId] });
      queryClient.invalidateQueries({ queryKey: ['unreadCount', currentStore.storeId] });
      // 이벤트 목록 및 통계 실시간 갱신 (type, date 무관하게 모두 갱신)
      queryClient.invalidateQueries({
        queryKey: ['eventList', currentStore.storeId],
        exact: false // 부분 매칭: type, startDate, endDate 무관하게 모두 갱신
      });
      queryClient.invalidateQueries({ queryKey: ['eventStats', currentStore.storeId] });
      console.log('[RouterProvider] ✅ 이벤트 목록 및 통계 갱신 요청');
    }

    // THEFT 또는 MISMATCH 알림 시 모달 표시
    if (notification.type === 'THEFT' || notification.type === 'MISMATCH') {
      setAlertNotification(notification);
      setIsAlertModalOpen(true);
      setLastEventId(notification.eventId);
      setLastEventTime(now);
    }
  }, [currentStore?.storeId, queryClient, lastEventId, lastEventTime]);

  // 알림 모달 - 확인하기 클릭
  const handleAlertConfirm = useCallback(() => {
    if (alertNotification?.eventId) {
      navigate(`/video-viewer/${alertNotification.eventId}`);
    }
    setIsAlertModalOpen(false);
    setAlertNotification(null);
  }, [alertNotification, navigate]);

  // 알림 모달 - 나중에 클릭
  const handleAlertLater = useCallback(() => {
    setIsAlertModalOpen(false);
    setAlertNotification(null);
  }, []);

  // 토큰 검증 중일 때 로딩 표시
  if (isValidating) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <span>로딩 중...</span>
      </div>
    );
  }

  return (
    <>
      {/* 인증된 사용자만 WebSocket 연결 */}
      {isAuthenticated && (
        <AuthenticatedWebSocket
          onCallRequest={handleCallRequest}
          onCallStatus={handleCallStatus}
          onNotification={handleNotification}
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

      {/* 알림 모달 (THEFT, MISMATCH) */}
      {isAuthenticated && (
        <AlertDetectionModal
          isOpen={isAlertModalOpen}
          type={alertNotification?.type}
          message={alertNotification?.message}
          onConfirm={handleAlertConfirm}
          onLater={handleAlertLater}
        />
      )}

      {/* 통화 컨트롤 (양방향 통화 중일 때만 표시) */}
      {isAuthenticated && isInCall && (
        <div style={{
          position: 'fixed',
          bottom: 0,
          left: 0,
          right: 0,
          background: 'linear-gradient(to top, rgba(0, 0, 0, 0.9) 0%, rgba(0, 0, 0, 0.6) 70%, transparent 100%)',
          padding: '40px 20px 20px',
          display: 'flex',
          justifyContent: 'center',
          zIndex: 100,
        }}>
          <CallControls
            eventId={eventId}
            onVideoClick={() => {
              if (eventId) {
                navigate(`/video-viewer/${eventId}`);
              }
            }}
          />
        </div>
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
