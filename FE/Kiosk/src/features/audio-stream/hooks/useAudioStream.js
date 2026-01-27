import { useRef, useCallback } from 'react';
import { fetchAudioToken } from '../api';
import OpenViduAudioSubscriber from '../lib/openviduSubscriber';
import useAudioStore from '../model/useAudioStore';

/**
 * Owner → Kiosk 단방향 오디오 수신 훅
 */
export const useAudioStream = () => {
  const subscriberRef = useRef(null);

  const {
    setSession,
    setSubscriber,
    setConnectionState,
    setReceiving,
    volume,
    isMuted,
    reset,
  } = useAudioStore();

  const connect = useCallback(async (sessionId, role = 'KIOSK') => {
    try {
      if (subscriberRef.current?.isConnected()) {
        console.log('[useAudioStream] 이미 연결됨');
        return;
      }

      setConnectionState('connecting');

      const token = await fetchAudioToken(sessionId, role);

      if (!subscriberRef.current) {
        subscriberRef.current = new OpenViduAudioSubscriber();
      }

      await subscriberRef.current.connect({
        sessionId,
        token,
        onStreamCreated: (subscriber) => {
          setSubscriber(subscriber);
          setReceiving(true);
          console.log('[useAudioStream] 스트림 수신 시작');
        },
        onStreamDestroyed: () => {
          setReceiving(false);
          console.log('[useAudioStream] 스트림 수신 종료');
        },
        onError: (error) => {
          setConnectionState('failed');
          console.error('[useAudioStream] 연결 실패:', error);
        },
      });

      setSession(subscriberRef.current.session);
      setConnectionState('connected');
      console.log('[useAudioStream] 연결 성공');

      return true;
    } catch (error) {
      setConnectionState('failed');
      console.error('[useAudioStream] 연결 에러:', error);
      throw error;
    }
  }, [setConnectionState, setSession, setSubscriber, setReceiving]);

  const disconnect = useCallback(async () => {
    try {
      if (subscriberRef.current) {
        await subscriberRef.current.disconnect();
        subscriberRef.current = null;
      }
      reset();
      console.log('[useAudioStream] 연결 해제');
    } catch (error) {
      console.error('[useAudioStream] 연결 해제 실패:', error);
    }
  }, [reset]);

  const setVolume = useCallback((newVolume) => {
    if (subscriberRef.current) {
      subscriberRef.current.setVolume(newVolume);
      useAudioStore.getState().setVolume(newVolume);
    }
  }, []);

  const toggleMute = useCallback(() => {
    if (subscriberRef.current) {
      const newMuted = !isMuted;
      subscriberRef.current.setMuted(newMuted);
      useAudioStore.getState().setMuted(newMuted);
    }
  }, [isMuted]);

  return {
    connect,
    disconnect,
    setVolume,
    toggleMute,
  };
};
