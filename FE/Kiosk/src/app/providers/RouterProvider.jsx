import { useEffect } from 'react';
import { BrowserRouter } from 'react-router-dom';
import { AppRoutes } from '@/app/routes';
import { useAudioStream } from '@/features/audio-stream';
import VoiceIndicator from '@/features/audio-stream/ui/VoiceIndicator';

export function RouterProvider() {
  const { connect, disconnect } = useAudioStream();

  useEffect(() => {
    const initAudioStream = async () => {
      try {
        await connect('kiosk-session-1', 'KIOSK');
        console.log('[Kiosk] 음성 스트림 연결 완료');
      } catch (error) {
        console.error('[Kiosk] 음성 스트림 연결 실패:', error);
      }
    };

    initAudioStream();

    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  return (
    <BrowserRouter>
      <VoiceIndicator />
      <AppRoutes />
    </BrowserRouter>
  );
}
