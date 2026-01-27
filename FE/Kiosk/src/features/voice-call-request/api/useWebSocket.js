import { useEffect, useRef } from 'react';
import { Client } from '@stomp/stompjs';
import SockJS from 'sockjs-client';

/**
 * WebSocket STOMP 연결 및 통화 알림 구독 (Kiosk용)
 * @param {Function} onCallAccepted - 통화 수락 콜백
 * @param {Function} onCallRejected - 통화 거절 콜백
 * @param {Function} onCallEnded - 통화 종료 콜백
 */
export const useKioskWebSocket = (onCallAccepted, onCallRejected, onCallEnded) => {
  const clientRef = useRef(null);

  useEffect(() => {
    // WebSocket 서버 URL
    const wsUrl = import.meta.env.VITE_WS_URL || '/ws';
    const storeId = import.meta.env.VITE_STORE_ID || '1';

    // STOMP 클라이언트 생성
    const client = new Client({
      webSocketFactory: () => new SockJS(wsUrl),
      debug: (str) => {
        if (import.meta.env.DEV) {
          console.log('[WebSocket]', str);
        }
      },
      reconnectDelay: 5000,
      heartbeatIncoming: 4000,
      heartbeatOutgoing: 4000,
    });

    // 연결 성공 시
    client.onConnect = () => {
      console.log('[Kiosk WebSocket] 연결 성공');

      // Kiosk 알림 구독 (BE 경로: /sub/kiosk/{storeId})
      client.subscribe(`/sub/kiosk/${storeId}`, (message) => {
        try {
          const notification = JSON.parse(message.body);
          console.log('[Kiosk WebSocket] 알림 수신:', notification);

          // 알림 타입에 따라 분기 처리
          switch (notification.type) {
            case 'CALL_ACCEPTED':
              if (onCallAccepted) {
                onCallAccepted(notification);
              }
              break;
            case 'CALL_REJECTED':
              if (onCallRejected) {
                onCallRejected(notification);
              }
              break;
            case 'CALL_ENDED':
              if (onCallEnded) {
                onCallEnded(notification);
              }
              break;
            default:
              console.log('[Kiosk WebSocket] 알 수 없는 알림 타입:', notification.type);
          }
        } catch (error) {
          console.error('[Kiosk WebSocket] 알림 파싱 실패:', error);
        }
      });
    };

    // 연결 에러 시
    client.onStompError = (frame) => {
      console.error('[Kiosk WebSocket] STOMP 에러:', frame.headers['message']);
      console.error('[Kiosk WebSocket] 상세:', frame.body);
    };

    // WebSocket 에러 시
    client.onWebSocketError = (error) => {
      console.error('[Kiosk WebSocket] WebSocket 에러:', error);
    };

    // 연결 종료 시
    client.onDisconnect = () => {
      console.log('[Kiosk WebSocket] 연결 종료');
    };

    // 연결 시작
    client.activate();
    clientRef.current = client;

    // 클린업: 컴포넌트 언마운트 시 연결 해제
    return () => {
      if (clientRef.current?.connected) {
        console.log('[Kiosk WebSocket] 연결 해제 중...');
        clientRef.current.deactivate();
      }
    };
  }, [onCallAccepted, onCallRejected, onCallEnded]);

  return {
    client: clientRef.current,
    isConnected: clientRef.current?.connected || false,
  };
};
