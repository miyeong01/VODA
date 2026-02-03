import { create } from 'zustand';

const createCameraState = () => ({
  OV: null,
  session: null,
  publisher: null,
  isConnected: false,
  error: null,
  cameraName: '',
});

export const usePublishStore = create((set, get) => ({
  cameras: {
    camera1: createCameraState(),
    camera2: createCameraState(),
  },

  setCameraState: (cameraId, state) =>
    set((prev) => ({
      cameras: {
        ...prev.cameras,
        [cameraId]: { ...prev.cameras[cameraId], ...state },
      },
    })),

  setCameraName: (cameraId, name) => {
    set((prev) => ({
      cameras: {
        ...prev.cameras,
        [cameraId]: { ...prev.cameras[cameraId], cameraName: name },
      },
    }));
    // 로컬스토리지에 저장
    localStorage.setItem(`cameraName_${cameraId}`, name);
  },

  loadCameraNames: () => {
    const validRoles = ['KIOSK', 'MAIN_HALL'];
    const stored1 = localStorage.getItem('cameraName_camera1');
    const stored2 = localStorage.getItem('cameraName_camera2');
    const camera1Name = validRoles.includes(stored1) ? stored1 : 'KIOSK';
    const camera2Name = validRoles.includes(stored2) ? stored2 : 'MAIN_HALL';
    // 잘못된 값이면 localStorage도 수정
    if (!validRoles.includes(stored1)) {
      localStorage.setItem('cameraName_camera1', camera1Name);
    }
    if (!validRoles.includes(stored2)) {
      localStorage.setItem('cameraName_camera2', camera2Name);
    }
    set((prev) => ({
      cameras: {
        camera1: { ...prev.cameras.camera1, cameraName: camera1Name },
        camera2: { ...prev.cameras.camera2, cameraName: camera2Name },
      },
    }));
  },

  resetCamera: (cameraId) =>
    set((prev) => ({
      cameras: {
        ...prev.cameras,
        [cameraId]: {
          ...createCameraState(),
          cameraName: prev.cameras[cameraId].cameraName,
        },
      },
    })),

  // 모든 활성 세션 정리 (앱 종료 시 사용)
  cleanupAllSessions: async () => {
    const { cameras } = get();
    const cleanupPromises = Object.entries(cameras).map(async ([cameraId, camera]) => {
      if (camera.session) {
        try {
          camera.session.disconnect();
          // 세션 정리 시간 확보
          await new Promise((resolve) => setTimeout(resolve, 50));
        } catch (err) {
          console.warn(`세션 정리 중 에러 (${cameraId}):`, err);
        }
      }
      // 전역 video element 제거
      const videoElement = document.getElementById(`openvidu-publisher-${cameraId}`);
      if (videoElement) {
        videoElement.remove();
      }
    });
    await Promise.all(cleanupPromises);
  },
}));
