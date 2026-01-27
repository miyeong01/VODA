import { useRef, useCallback } from 'react';
import { useOpenViduToken } from '../api/useOpenViduToken';
import OpenViduAudioPublisher from '../lib/openviduPublisher';
import useCallStore from '../model/useCallStore';

/**
 * Owner → Kiosk 단방향 오디오 발행 훅
 */
export const useAudioPublish = () => {
  const publisherRef = useRef(null);
  const { mutateAsync: getToken } = useOpenViduToken();

  const {
    setPublisher,
    setSession,
    setConnectionState,
    setPushing,
  } = useCallStore();

  const connect = useCallback(async (sessionId, role = 'OWNER') => {
    try {
      if (publisherRef.current?.isConnected()) {
        console.log('[useAudioPublish] 이미 연결됨');
        return;
      }

      setConnectionState('connecting');

      const token = await getToken({ sessionId, role });

      if (!publisherRef.current) {
        publisherRef.current = new OpenViduAudioPublisher();
      }

      await publisherRef.current.connect({
        sessionId,
        token,
        onConnected: () => {
          setConnectionState('connected');
          setPublisher(publisherRef.current.publisher);
          setSession(publisherRef.current.session);
          console.log('[useAudioPublish] 연결 성공');
        },
        onError: (error) => {
          setConnectionState('failed');
          console.error('[useAudioPublish] 연결 실패:', error);
        },
      });

      return true;
    } catch (error) {
      setConnectionState('failed');
      console.error('[useAudioPublish] 연결 에러:', error);
      throw error;
    }
  }, [getToken, setConnectionState, setPublisher, setSession]);

  const startTalking = useCallback(async () => {
    try {
      if (!publisherRef.current?.isConnected()) {
        console.warn('[useAudioPublish] 세션이 연결되지 않았습니다.');
        return;
      }
      await publisherRef.current.startPublishing();
      setPushing(true);
      console.log('[useAudioPublish] 말하기 시작');
    } catch (error) {
      console.error('[useAudioPublish] 발행 시작 실패:', error);
    }
  }, [setPushing]);

  const stopTalking = useCallback(async () => {
    try {
      if (!publisherRef.current) return;
      await publisherRef.current.stopPublishing();
      setPushing(false);
      console.log('[useAudioPublish] 말하기 중지');
    } catch (error) {
      console.error('[useAudioPublish] 발행 중지 실패:', error);
    }
  }, [setPushing]);

  const disconnect = useCallback(async () => {
    try {
      if (publisherRef.current) {
        await publisherRef.current.disconnect();
        publisherRef.current = null;
      }
      setConnectionState('idle');
      setPushing(false);
      setPublisher(null);
      setSession(null);
      console.log('[useAudioPublish] 연결 해제');
    } catch (error) {
      console.error('[useAudioPublish] 연결 해제 실패:', error);
    }
  }, [setConnectionState, setPushing, setPublisher, setSession]);

  const toggleMute = useCallback(() => {
    if (publisherRef.current) {
      const currentMuted = useCallStore.getState().isMuted;
      const newMuted = !currentMuted;
      publisherRef.current.setMuted(newMuted);
      useCallStore.getState().setMuted(newMuted);
    }
  }, []);

  return {
    connect,
    disconnect,
    startTalking,
    stopTalking,
    toggleMute,
  };
};
