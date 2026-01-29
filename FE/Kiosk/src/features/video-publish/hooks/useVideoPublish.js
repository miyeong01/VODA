import { usePublishStore } from '../model/usePublishStore';
import { fetchPublishToken } from '../api';
import {
  createPublisher,
  connectAndPublish,
  disconnectSession,
  getAvailableCameras,
} from '../lib/openviduPublisher';

export const useVideoPublish = (cameraId, sessionId) => {
  // Selector를 사용하여 해당 카메라의 상태만 구독 (불필요한 재렌더링 방지)
  const cameraState = usePublishStore((state) => state.cameras[cameraId]);
  const setCameraState = usePublishStore((state) => state.setCameraState);
  const setCameraName = usePublishStore((state) => state.setCameraName);
  const resetCamera = usePublishStore((state) => state.resetCamera);

  const initCamera = async (videoSource = undefined) => {
    try {
      // 기존 세션이 있다면 먼저 정리하고 완료를 기다림
      if (cameraState?.session) {
        console.log(`[${cameraId}] 기존 세션 정리 중...`);
        await disconnectSession(cameraState.session, cameraId);
        console.log(`[${cameraId}] 기존 세션 정리 완료`);
      }

      setCameraState(cameraId, { error: null });
      console.log(`[${cameraId}] 카메라 초기화 시작...`);
      const { OV, session, publisher } = await createPublisher(videoSource, cameraId);
      setCameraState(cameraId, { OV, session, publisher });
      console.log(`[${cameraId}] 카메라 초기화 완료`);
    } catch (err) {
      const errorMessage =
        err.name === 'NotAllowedError'
          ? '카메라 권한이 거부되었습니다.'
          : `카메라 초기화 실패: ${err.message}`;
      setCameraState(cameraId, { error: errorMessage });
      console.error(`[${cameraId}] 카메라 초기화 실패:`, err);
    }
  };

  const startPublish = async () => {
    const { session, publisher, cameraName } = cameraState;

    if (!session || !publisher) {
      setCameraState(cameraId, { error: '카메라를 먼저 시작해주세요.' });
      return;
    }

    try {
      setCameraState(cameraId, { error: null });
      console.log(`[${cameraId}] 송출 시작... (세션: ${sessionId}, 이름: ${cameraName})`);
      const token = await fetchPublishToken(sessionId, cameraName);
      await connectAndPublish(session, publisher, token, cameraName);
      setCameraState(cameraId, { isConnected: true });
      console.log(`[${cameraId}] 송출 시작 완료`);
    } catch (err) {
      setCameraState(cameraId, { error: `송출 실패: ${err.message}` });
      console.error(`[${cameraId}] 송출 실패:`, err);
    }
  };

  const stopPublish = async () => {
    console.log(`[${cameraId}] 송출 중지...`);
    const { session } = cameraState;
    await disconnectSession(session, cameraId);
    resetCamera(cameraId);
    console.log(`[${cameraId}] 송출 중지 완료`);
  };

  const updateCameraName = (name) => {
    setCameraName(cameraId, name);
  };

  // 화면 전환 시에도 스트리밍 유지를 위해 자동 cleanup 제거
  // 세션은 Zustand 스토어에 유지되며, stopPublish 호출 시에만 종료됨

  return {
    ...cameraState,
    initCamera,
    startPublish,
    stopPublish,
    updateCameraName,
    getAvailableCameras,
  };
};
