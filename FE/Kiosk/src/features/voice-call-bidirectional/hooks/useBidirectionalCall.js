import { useRef, useCallback } from 'react';
import { fetchAudioToken } from '../../audio-stream/api';
import { endCall as endCallApi } from '../../voice-call-request/api/callRequest';
import OpenViduBidirectional from '../lib/openviduBidirectional';
import useBidirectionalStore from '../model/useBidirectionalStore';

/**
 * Kiosk ↔ Owner 양방향 음성 통신 훅
 */
export const useBidirectionalCall = () => {
  const bidirectionalRef = useRef(null);

  const {
    callId,
    setCallId,
    setSession,
    setPublisher,
    setSubscriber,
    setConnectionState,
    setReceiving,
    isMuted,
    isRemoteMuted,
    reset,
  } = useBidirectionalStore();

  const connect = useCallback(async (sessionId, role = 'KIOSK', callId = null) => {
    try {
      console.log('[useBidirectionalCall] 연결 시작 - callId:', callId, 'sessionId:', sessionId);

      // 🆕 이미 연결되어 있으면 먼저 disconnect
      if (bidirectionalRef.current?.isConnected()) {
        console.log('[useBidirectionalCall] 기존 연결 해제 중...');
        await bidirectionalRef.current.disconnect();
        bidirectionalRef.current = null;
      }

      setConnectionState('connecting');

      // callId 저장
      if (callId) {
        setCallId(callId);
      }

      const token = await fetchAudioToken(sessionId, role);

      if (!bidirectionalRef.current) {
        bidirectionalRef.current = new OpenViduBidirectional();
      }

      await bidirectionalRef.current.connect({
        sessionId,
        token,
        onStreamCreated: (subscriber) => {
          setSubscriber(subscriber);
          setReceiving(true);
          console.log('[useBidirectionalCall] 상대방 음성 수신 시작');
        },
        onStreamDestroyed: () => {
          setReceiving(false);
          console.log('[useBidirectionalCall] 상대방 음성 수신 종료');
        },
        onError: (error) => {
          setConnectionState('failed');
          console.error('[useBidirectionalCall] 연결 실패:', error);
        },
      });

      setSession(bidirectionalRef.current.session);
      setPublisher(bidirectionalRef.current.publisher);
      setConnectionState('connected');
      console.log('[useBidirectionalCall] 양방향 연결 성공');

      return true;
    } catch (error) {
      setConnectionState('failed');
      console.error('[useBidirectionalCall] 연결 에러:', error);
      throw error;
    }
  }, [setConnectionState, setSession, setPublisher, setSubscriber, setReceiving, setCallId]);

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
      reset();
      console.log('[useBidirectionalCall] 통화 종료 완료');
    } catch (error) {
      console.error('[useBidirectionalCall] 통화 종료 실패:', error);

      // 에러가 발생해도 로컬 상태는 정리
      if (bidirectionalRef.current) {
        await bidirectionalRef.current.disconnect();
        bidirectionalRef.current = null;
      }
      reset();
    }
  }, [callId, reset]);

  const toggleMute = useCallback(() => {
    if (bidirectionalRef.current) {
      const newMuted = !isMuted;
      bidirectionalRef.current.setMuted(newMuted);
      useBidirectionalStore.getState().setMuted(newMuted);
    }
  }, [isMuted]);

  const toggleRemoteMute = useCallback(() => {
    if (bidirectionalRef.current) {
      const newMuted = !isRemoteMuted;
      bidirectionalRef.current.setRemoteMuted(newMuted);
      useBidirectionalStore.getState().setRemoteMuted(newMuted);
    }
  }, [isRemoteMuted]);

  const setVolume = useCallback((volume) => {
    if (bidirectionalRef.current) {
      bidirectionalRef.current.setVolume(volume);
      useBidirectionalStore.getState().setVolume(volume);
    }
  }, []);

  return {
    connect,
    disconnect,
    toggleMute,
    toggleRemoteMute,
    setVolume,
  };
};
