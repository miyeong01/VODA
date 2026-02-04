import { useEffect, useRef } from 'react';
import { useStreamStore } from '../model/useStreamStore';
import { useStreamToken } from '../api/useStreamToken';
import { initSession, connectSession, disconnectSession } from '../lib/openviduClient';

export const useVideoStream = (sessionId) => {
  const sessionRef = useRef(null);

  const { session, subscribers, isConnected, error, addSubscriber, removeSubscriber, setSession, setError, reset } =
    useStreamStore();

  const { mutateAsync: fetchToken } = useStreamToken();

  const connect = async () => {
    // 이미 연결되어 있으면 스킵
    if (isConnected) {
      return;
    }

    try {
      const token = await fetchToken(sessionId);
      const newSession = initSession();
      sessionRef.current = newSession;

      await connectSession(newSession, token, {
        onStreamCreated: ({ streamManager, name }) => {
          addSubscriber({ streamManager, name });
        },
        onStreamDestroyed: (streamId) => {
          removeSubscriber(streamId);
        },
        onException: (exception) => {
          setError(exception.message);
        },
      });

      setSession(newSession);
    } catch (err) {
      setError(err.message || '연결 실패');
    }
  };

  const disconnect = () => {
    if (sessionRef.current) {
      disconnectSession(sessionRef.current);
      sessionRef.current = null;
    }
    reset();
  };

  useEffect(() => {
    // sessionId가 없으면 아무것도 안 함
    if (!sessionId) return;

    // 기존 연결이 있으면 먼저 끊기
    if (sessionRef.current) {
      disconnectSession(sessionRef.current);
      sessionRef.current = null;
      reset();  // Zustand 상태 초기화
    }

    // 새 sessionId로 연결
    connect();

    // cleanup: 컴포넌트 언마운트 시 연결 해제
    return () => {
      if (sessionRef.current) {
        disconnectSession(sessionRef.current);
        sessionRef.current = null;
      }
      reset();
    };
  }, [sessionId]);  // sessionId가 바뀔 때마다 재연결

  return {
    subscribers,
    isConnected,
    error,
    connect,
    disconnect,
  };
};
