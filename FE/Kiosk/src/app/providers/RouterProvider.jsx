import { useEffect } from 'react';
import { BrowserRouter } from 'react-router-dom';
import { AppRoutes } from '@/app/routes';
import { useAudioStream } from '@/features/audio-stream';
import { usePublishStore } from '@/features/video-publish';
import { useKioskStore } from '@/features/store';
import VoiceIndicator from '@/features/audio-stream/ui/VoiceIndicator';
import { AlertOverlay } from '@/widgets/alert-overlay';

export function RouterProvider() {
  const { connect, disconnect } = useAudioStream();
  const { cleanupAllSessions } = usePublishStore();
  const { storeId } = useKioskStore();

  useEffect(() => {
    const initAudioStream = async () => {
      try {
        // 단방향 음성(PTT)용 세션 - 영상/양방향통화와 분리된 별도 세션
        const effectiveStoreId = storeId || 1;
        const pttSessionId = `ptt-store-${effectiveStoreId}`;
        await connect(pttSessionId, 'KIOSK');
        console.log('[Kiosk] 단방향 음성(PTT) 스트림 연결 완료 - sessionId:', pttSessionId);
      } catch (error) {
        console.error('[Kiosk] 단방향 음성 스트림 연결 실패:', error);
      }
    };

    initAudioStream();

    // 컴포넌트 마운트 시 한 번만 연결하고, 언마운트 시에만 해제
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // 브라우저 종료/새로고침 시 비디오 세션 정리
  useEffect(() => {
    const handleBeforeUnload = () => {
      cleanupAllSessions();
    };

    window.addEventListener('beforeunload', handleBeforeUnload);

    return () => {
      window.removeEventListener('beforeunload', handleBeforeUnload);
    };
  }, [cleanupAllSessions]);

  return (
    <BrowserRouter>
      <VoiceIndicator />
      <AppRoutes />
      <AlertOverlay />
    </BrowserRouter>
  );
}
