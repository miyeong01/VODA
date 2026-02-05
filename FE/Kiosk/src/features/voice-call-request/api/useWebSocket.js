import { useEffect, useRef } from 'react';
import { Client } from '@stomp/stompjs';
import SockJS from 'sockjs-client';

/**
 * WebSocket STOMP 연결 및 통화 알림 구독 (Kiosk용)
 * @param {number|string} storeId - 구독할 점포 ID
 * @param {Function} onCallAccepted - 통화 수락 콜백
 * @param {Function} onCallRejected - 통화 거절 콜백
 * @param {Function} onCallEnded - 통화 종료 콜백
 * @param {Function} onNotification - 알림 콜백 (THEFT 등)
 */
export const useKioskWebSocket = (storeId, onCallAccepted, onCallRejected, onCallEnded, onNotification) => {
  const clientRef = useRef(null);

  // 콜백 함수들을 ref로 저장하여 최신 값 유지 (의존성 배열에서 제외)
  const callbacksRef = useRef({
    onCallAccepted,
    onCallRejected,
    onCallEnded,
    onNotification
  });

  // 콜백이 변경되면 ref 업데이트
  useEffect(() => {
    callbacksRef.current = {
      onCallAccepted,
      onCallRejected,
      onCallEnded,
      onNotification
    };
  }, [onCallAccepted, onCallRejected, onCallEnded, onNotification]);

  useEffect(() => {
    // storeId가 없으면 연결하지 않음
    if (!storeId) {
      console.log('[Kiosk WebSocket] storeId 없음, 연결 대기');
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
      reconnectDelay: 5000,
      heartbeatIncoming: 4000,
      heartbeatOutgoing: 4000,
    });

    // 연결 성공 시
    client.onConnect = () => {
      console.log('[Kiosk WebSocket] 연결 성공, storeId:', storeId);

      // Kiosk 알림 구독 (BE 경로: /sub/kiosk/{storeId})
      client.subscribe(`/sub/kiosk/${storeId}`, (message) => {
        try {
          const notification = JSON.parse(message.body);
          console.log('[Kiosk WebSocket] 알림 수신:', notification);

          // 알림 타입에 따라 분기 처리 (최신 콜백 사용)
          switch (notification.type) {
            case 'CALL_ACCEPTED':
              if (callbacksRef.current.onCallAccepted) {
                callbacksRef.current.onCallAccepted(notification);
              }
              break;
            case 'CALL_REJECTED':
              if (callbacksRef.current.onCallRejected) {
                callbacksRef.current.onCallRejected(notification);
              }
              break;
            case 'CALL_ENDED':
              if (callbacksRef.current.onCallEnded) {
                callbacksRef.current.onCallEnded(notification);
              }
              break;
            default:
              // =================================
              // [GREETING] 손님 입장 시 인사 TTS 재생
              // =================================
              if (notification.type === 'GREETING' && notification.voiceUrl) {
                console.log('[WebSocket] 👋 GREETING 알림 수신:', notification);

                // TTS 재생
                const audio = new Audio(notification.voiceUrl);
                audio.play().catch(err => console.warn('[TTS] 인사 음성 재생 실패:', err));

                // 알림 콜백 호출 (필요한 경우)
                if (callbacksRef.current.onNotification) {
                  callbacksRef.current.onNotification(notification);
                }
              }

              // =================================
              // [기타] THEFT, MISMATCH 등 기타 알림 처리
              // =================================
              else if (notification.type === 'THEFT' || notification.type === 'MISMATCH') {
                console.log('[WebSocket] 📢 알림 수신:', notification.type);

                // 콜백 호출
                if (callbacksRef.current.onNotification) {
                  callbacksRef.current.onNotification(notification);
                }
              } else {
                console.log('[Kiosk WebSocket] 알 수 없는 알림 타입:', notification.type);
              }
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
  }, [storeId]); // storeId만 의존성으로 유지

  return {
    client: clientRef.current,
    isConnected: clientRef.current?.connected || false,
  };
};
