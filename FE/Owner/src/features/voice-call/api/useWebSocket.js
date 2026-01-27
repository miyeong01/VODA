import { useEffect, useRef } from 'react';
import { Client } from '@stomp/stompjs';
import SockJS from 'sockjs-client';

/**
 * WebSocket STOMP 연결 및 통화 알림 구독
 * @param {Function} onCallRequest - 통화 요청 수신 콜백
 * @param {Function} onCallStatus - 통화 상태 변경 콜백
 */
export const useWebSocket = (onCallRequest, onCallStatus) => {
  const clientRef = useRef(null);

  useEffect(() => {
    // WebSocket 서버 URL (환경변수 또는 기본값)
    const wsUrl = import.meta.env.VITE_WS_URL || '/ws';

    // STOMP 클라이언트 생성
    const client = new Client({
      webSocketFactory: () => new SockJS(wsUrl),
      debug: (str) => {
        if (import.meta.env.DEV) {
          console.log('[WebSocket]', str);
        }
      },
      reconnectDelay: 5000, // 재연결 딜레이 5초
      heartbeatIncoming: 4000,
      heartbeatOutgoing: 4000,
    });

    // 연결 성공 시
    client.onConnect = () => {
      console.log('[WebSocket] 연결 성공');

      // 통화 요청 알림 구독
      client.subscribe('/topic/call-request', (message) => {
        try {
          const callRequest = JSON.parse(message.body);
          console.log('[WebSocket] 통화 요청 수신:', callRequest);

          if (onCallRequest) {
            onCallRequest(callRequest);
          }
        } catch (error) {
          console.error('[WebSocket] 통화 요청 파싱 실패:', error);
        }
      });

      // 통화 상태 변경 구독
      client.subscribe('/topic/call-status', (message) => {
        try {
          const status = JSON.parse(message.body);
          console.log('[WebSocket] 통화 상태 변경:', status);

          if (onCallStatus) {
            onCallStatus(status);
          }
        } catch (error) {
          console.error('[WebSocket] 상태 파싱 실패:', error);
        }
      });
    };

    // 연결 에러 시
    client.onStompError = (frame) => {
      console.error('[WebSocket] STOMP 에러:', frame.headers['message']);
      console.error('[WebSocket] 상세:', frame.body);
    };

    // WebSocket 에러 시
    client.onWebSocketError = (error) => {
      console.error('[WebSocket] WebSocket 에러:', error);
    };

    // 연결 종료 시
    client.onDisconnect = () => {
      console.log('[WebSocket] 연결 종료');
    };

    // 연결 시작
    client.activate();
    clientRef.current = client;

    // 클린업: 컴포넌트 언마운트 시 연결 해제
    return () => {
      if (clientRef.current?.connected) {
        console.log('[WebSocket] 연결 해제 중...');
        clientRef.current.deactivate();
      }
    };
  }, [onCallRequest, onCallStatus]);

  return {
    client: clientRef.current,
    isConnected: clientRef.current?.connected || false,
  };
};
