import { useRef, useCallback } from 'react';
import { useOpenViduToken } from '../api/useOpenViduToken';
import { endCall as endCallApi } from '../api/callApi';
import OpenViduBidirectional from '../lib/openviduBidirectional';
import useBidirectionalStore from '../model/useBidirectionalStore';

/**
 * Owner ↔ Kiosk 양방향 음성 통화 훅
 */
export const useBidirectionalCall = () => {
  const bidirectionalRef = useRef(null);
  const { mutateAsync: getToken } = useOpenViduToken();

  const {
    callId,
    startCall,
    endCall,
    setPublisher,
    setSubscriber,
    setSession,
    setConnectionState,
    setBidirectionalInstance,
    isMuted,
    setMuted,
  } = useBidirectionalStore();

  /**
   * 양방향 통화 연결
   */
  const connect = useCallback(async ({ sessionId, role = 'OWNER', callId = null, eventId = null, callType = 'customer-request', cameraId = null }) => {
    try {
      console.log('[useBidirectionalCall] 연결 시작 - callId:', callId, 'sessionId:', sessionId);

      // 🆕 이미 연결되어 있으면 먼저 disconnect
      if (bidirectionalRef.current?.isConnected()) {
        console.log('[useBidirectionalCall] 기존 연결 해제 중...');
        await bidirectionalRef.current.disconnect();
        bidirectionalRef.current = null;
      }

      setConnectionState('connecting');

      // 1. OpenVidu 토큰 발급
      const token = await getToken({ sessionId, role });

      // 2. OpenVidu 클라이언트 생성
      if (!bidirectionalRef.current) {
        bidirectionalRef.current = new OpenViduBidirectional();
      }

      // 3. 세션 연결
      await bidirectionalRef.current.connect({
        sessionId,
        token,
        onConnected: () => {
          setConnectionState('connected');
          setPublisher(bidirectionalRef.current.publisher);
          setSession(bidirectionalRef.current.session);

          // OpenVidu 인스턴스를 store에 저장 (전역 공유)
          setBidirectionalInstance(bidirectionalRef.current);

          // 통화 시작 상태 업데이트 (callId 포함)
          startCall({ callId, eventId, callType, cameraId });

          console.log('[useBidirectionalCall] 양방향 통화 연결 성공');
        },
        onStreamCreated: (subscriber) => {
          setSubscriber(subscriber);
          console.log('[useBidirectionalCall] 원격 스트림 수신');
        },
        onError: (error) => {
          setConnectionState('failed');
          console.error('[useBidirectionalCall] 연결 실패:', error);
        },
      });

      return true;
    } catch (error) {
      setConnectionState('failed');
      console.error('[useBidirectionalCall] 연결 에러:', error);
      throw error;
    }
  }, [getToken, setConnectionState, setPublisher, setSubscriber, setSession, startCall]);

  /**
   * 마이크 음소거 토글
   */
  const toggleMute = useCallback(() => {
    if (bidirectionalRef.current?.isConnected()) {
      const newMuted = !isMuted;
      bidirectionalRef.current.setMuted(newMuted);
      setMuted(newMuted);
      console.log('[useBidirectionalCall] 마이크:', newMuted ? '음소거' : '활성');
    }
  }, [isMuted, setMuted]);

  /**
   * 마이크 음소거 상태 직접 설정
   */
  const setMutedState = useCallback((muted) => {
    if (bidirectionalRef.current?.isConnected()) {
      bidirectionalRef.current.setMuted(muted);
      setMuted(muted);
    }
  }, [setMuted]);

  /**
   * 원격 오디오 음소거 토글 (스피커)
   */
  const toggleRemoteMute = useCallback(() => {
    if (bidirectionalRef.current?.isConnected()) {
      const currentMuted = bidirectionalRef.current.audioElement?.muted || false;
      bidirectionalRef.current.setRemoteMuted(!currentMuted);
    }
  }, []);

  /**
   * 볼륨 조절
   */
  const setVolume = useCallback((volume) => {
    if (bidirectionalRef.current?.isConnected()) {
      bidirectionalRef.current.setVolume(volume);
    }
  }, []);

  /**
   * 통화 종료
   * @param {boolean} skipApiCall - true면 백엔드 API 호출 생략 (상대방이 종료한 경우)
   */
  const disconnect = useCallback(async (skipApiCall = false) => {
    try {
      console.log('[useBidirectionalCall] 통화 종료 시작 - callId:', callId, 'skipApiCall:', skipApiCall);

      // 1. 백엔드에 통화 종료 API 호출 (내가 종료 버튼을 누른 경우에만)
      if (!skipApiCall && callId) {
        console.log('[useBidirectionalCall] endCall API 호출 - callId:', callId);
        await endCallApi(callId);
        console.log('[useBidirectionalCall] endCall API 완료');
      }

      // 2. WebRTC 연결 해제
      if (bidirectionalRef.current) {
        await bidirectionalRef.current.disconnect();
        bidirectionalRef.current = null;
      }

      // 3. 상태 초기화
      setConnectionState('idle');
      setPublisher(null);
      setSubscriber(null);
      setSession(null);
      endCall();

      console.log('[useBidirectionalCall] 통화 종료 완료');
    } catch (error) {
      console.error('[useBidirectionalCall] 통화 종료 실패:', error);

      // 에러가 발생해도 로컬 상태는 정리
      if (bidirectionalRef.current) {
        await bidirectionalRef.current.disconnect();
        bidirectionalRef.current = null;
      }
      setConnectionState('idle');
      setPublisher(null);
      setSubscriber(null);
      setSession(null);
      endCall();
    }
  }, [callId, setConnectionState, setPublisher, setSubscriber, setSession, endCall]);

  return {
    connect,
    disconnect,
    toggleMute,
    setMuted: setMutedState,
    toggleRemoteMute,
    setVolume,
  };
};
