import { useRef, useCallback } from 'react';
import { fetchAudioToken } from '../../audio-stream/api';
import OpenViduBidirectional from '../lib/openviduBidirectional';
import useBidirectionalStore from '../model/useBidirectionalStore';

/**
 * Kiosk ↔ Owner 양방향 음성 통신 훅
 */
export const useBidirectionalCall = () => {
  const bidirectionalRef = useRef(null);

  const {
    setSession,
    setPublisher,
    setSubscriber,
    setConnectionState,
    setReceiving,
    isMuted,
    isRemoteMuted,
    reset,
  } = useBidirectionalStore();

  const connect = useCallback(async (sessionId, role = 'KIOSK') => {
    try {
      // 🆕 이미 연결되어 있으면 먼저 disconnect
      if (bidirectionalRef.current?.isConnected()) {
        console.log('[useBidirectionalCall] 기존 연결 해제 중...');
        await bidirectionalRef.current.disconnect();
        bidirectionalRef.current = null;
      }

      setConnectionState('connecting');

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
  }, [setConnectionState, setSession, setPublisher, setSubscriber, setReceiving]);

  const disconnect = useCallback(async () => {
    try {
      if (bidirectionalRef.current) {
        await bidirectionalRef.current.disconnect();
        bidirectionalRef.current = null;
      }
      reset();
      console.log('[useBidirectionalCall] 연결 해제');
    } catch (error) {
      console.error('[useBidirectionalCall] 연결 해제 실패:', error);
    }
  }, [reset]);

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
