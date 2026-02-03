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
    setBidirectionalInstance,
    setConnectionState,
    setReceiving,
    isMuted,
    isRemoteMuted,
    reset,
  } = useBidirectionalStore();

  const connect = useCallback(async (sessionId, role = 'KIOSK', callId = null) => {
    try {
      console.log('[useBidirectionalCall] 연결 시작 - callId:', callId, 'sessionId:', sessionId);

      // 🆕 이미 연결되어 있으면 먼저 disconnect (Store 또는 ref에서 확인)
      const existingInstance = useBidirectionalStore.getState().bidirectionalInstance || bidirectionalRef.current;
      if (existingInstance?.isConnected()) {
        console.log('[useBidirectionalCall] 기존 연결 해제 중...');
        await existingInstance.disconnect();
        bidirectionalRef.current = null;
        useBidirectionalStore.getState().setBidirectionalInstance(null);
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
      setBidirectionalInstance(bidirectionalRef.current);  // Store에 인스턴스 저장 (전역 공유)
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
    // Store에서 현재 상태 가져오기 (다른 컴포넌트에서 호출해도 동작하도록)
    const currentCallId = useBidirectionalStore.getState().callId;
    const instance = useBidirectionalStore.getState().bidirectionalInstance || bidirectionalRef.current;

    try {
      console.log('[useBidirectionalCall] 통화 종료 시작 - callId:', currentCallId, 'skipApiCall:', skipApiCall);

      // 1. 백엔드에 통화 종료 API 호출 (내가 종료 버튼을 누른 경우에만)
      if (!skipApiCall && currentCallId) {
        console.log('[useBidirectionalCall] endCall API 호출 - callId:', currentCallId);
        await endCallApi(currentCallId);
        console.log('[useBidirectionalCall] endCall API 완료');
      }

      // 2. WebRTC 연결 해제 (Store 또는 ref에서 인스턴스 가져옴)
      if (instance) {
        console.log('[useBidirectionalCall] WebRTC 연결 해제 중...');
        await instance.disconnect();
        bidirectionalRef.current = null;
      } else {
        console.warn('[useBidirectionalCall] 인스턴스가 없음 - 이미 해제되었거나 연결되지 않음');
      }

      // 3. 상태 초기화
      reset();
      console.log('[useBidirectionalCall] 통화 종료 완료 - 마이크 리소스 해제됨');
    } catch (error) {
      console.error('[useBidirectionalCall] 통화 종료 실패:', error);

      // 에러가 발생해도 로컬 상태는 정리
      if (instance) {
        try {
          await instance.disconnect();
        } catch (e) {
          console.error('[useBidirectionalCall] 강제 연결 해제 실패:', e);
        }
        bidirectionalRef.current = null;
      }
      reset();
    }
  }, [reset]);

  const toggleMute = useCallback(() => {
    const instance = useBidirectionalStore.getState().bidirectionalInstance || bidirectionalRef.current;
    if (instance) {
      const newMuted = !useBidirectionalStore.getState().isMuted;
      instance.setMuted(newMuted);
      useBidirectionalStore.getState().setMuted(newMuted);
    }
  }, []);

  const toggleRemoteMute = useCallback(() => {
    const instance = useBidirectionalStore.getState().bidirectionalInstance || bidirectionalRef.current;
    if (instance) {
      const newMuted = !useBidirectionalStore.getState().isRemoteMuted;
      instance.setRemoteMuted(newMuted);
      useBidirectionalStore.getState().setRemoteMuted(newMuted);
    }
  }, []);

  const setVolume = useCallback((volume) => {
    const instance = useBidirectionalStore.getState().bidirectionalInstance || bidirectionalRef.current;
    if (instance) {
      instance.setVolume(volume);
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
