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
    const camera1Name = localStorage.getItem('cameraName_camera1') || '키오스크';
    const camera2Name = localStorage.getItem('cameraName_camera2') || 'cctv1';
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
  cleanupAllSessions: () => {
    const { cameras } = get();
    Object.entries(cameras).forEach(([cameraId, camera]) => {
      if (camera.session) {
        camera.session.disconnect();
      }
      // 전역 video element 제거
      const videoElement = document.getElementById(`openvidu-publisher-${cameraId}`);
      if (videoElement) {
        videoElement.remove();
      }
    });
  },
}));
