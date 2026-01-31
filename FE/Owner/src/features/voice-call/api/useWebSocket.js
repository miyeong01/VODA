import { useEffect, useRef } from 'react';
import { Client } from '@stomp/stompjs';
import SockJS from 'sockjs-client';

/**
 * WebSocket STOMP 연결 및 통화 알림 구독
 * @param {number|string} storeId - 구독할 점포 ID
 * @param {Function} onCallRequest - 통화 요청 수신 콜백
 * @param {Function} onCallStatus - 통화 상태 변경 콜백
 */
<<<<<<< HEAD
export const useWebSocket = (storeId, onCallRequest, onCallStatus) => {
=======
export const useWebSocket = (onCallRequest, onCallStatus, onNotification) => {
>>>>>>> develop
  const clientRef = useRef(null);

  useEffect(() => {
    // storeId가 없으면 연결하지 않음
    if (!storeId) {
      console.log('[WebSocket] storeId 없음, 연결 대기');
      return;
    }

    // WebSocket 서버 URL - 상대 경로 사용 (프록시 방식)
    // - 로컬 개발: /ws → Vite 프록시 → localhost:8080/ws
    // - Docker/배포: /ws → Nginx 프록시 → backend:8080/ws
    const wsPath = import.meta.env.VITE_WS_URL || '/ws';
    const wsUrl = `${window.location.origin}${wsPath}`;

    // STOMP 클라이언트 생성
    const client = new Client({
      webSocketFactory: () => {
        // SockJS 옵션: WebSocket과 XHR만 사용 (JSONP, EventSource 비활성화)
        return new SockJS(wsUrl, null, {
          transports: ['websocket', 'xhr-streaming', 'xhr-polling']
        });
      },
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
      console.log('[WebSocket] 연결 성공, storeId:', storeId);

      // Owner 알림 구독 (BE 경로: /sub/owner/{storeId})
      client.subscribe(`/sub/owner/${storeId}`, (message) => {
        try {
          const notification = JSON.parse(message.body);
          console.log('[WebSocket] Owner 알림 수신:', notification);

          // 알림 타입에 따라 분기 처리
          if (notification.type === 'CALL_REQUEST') {
            if (onCallRequest) {
              onCallRequest(notification);
            }
          } else if (notification.type === 'CALL_ACCEPTED' ||
            notification.type === 'CALL_REJECTED' ||
            notification.type === 'CALL_ENDED') {
            if (onCallStatus) {
              onCallStatus(notification);
            }
          } else if (notification.type === 'THEFT' || notification.type === 'MISMATCH') {
            if (onNotification) {
              onNotification(notification);
            }
          }
        } catch (error) {
          console.error('[WebSocket] 알림 파싱 실패:', error);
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
<<<<<<< HEAD
  }, [storeId, onCallRequest, onCallStatus]);
=======
  }, [onCallRequest, onCallStatus, onNotification]);
>>>>>>> develop

  return {
    client: clientRef.current,
    isConnected: clientRef.current?.connected || false,
  };
};
