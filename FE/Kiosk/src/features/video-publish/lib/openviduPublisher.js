import { OpenVidu } from 'openvidu-browser';

export const createPublisher = async (videoSource = undefined, cameraId = '') => {
  const OV = new OpenVidu();
  const session = OV.initSession();

  session.on('exception', (exception) => {
    console.error('Session exception:', exception);
  });

  const publisher = await OV.initPublisherAsync(undefined, {
    audioSource: false,
    videoSource: videoSource,
    publishAudio: false,
    publishVideo: true,
    resolution: '640x480',
    frameRate: 30,
    mirror: false,
  });

  // 전역 video element를 body에 추가하여 컴포넌트 생명주기와 독립적으로 관리
  const videoId = `openvidu-publisher-${cameraId}`;

  // 기존 element가 있다면 재사용
  let globalVideoElement = document.getElementById(videoId);

  if (!globalVideoElement) {
    globalVideoElement = document.createElement('video');
    globalVideoElement.id = videoId;
    globalVideoElement.autoplay = true;
    globalVideoElement.playsInline = true;
    globalVideoElement.muted = true;

    // 절대 위치로 고정, CSS로만 위치 조정
    globalVideoElement.style.position = 'fixed';
    globalVideoElement.style.width = '640px';
    globalVideoElement.style.height = '480px';
    globalVideoElement.style.objectFit = 'cover';
    globalVideoElement.style.zIndex = '1000';
    globalVideoElement.style.display = 'none'; // 기본적으로 숨김

    document.body.appendChild(globalVideoElement);
  }

  publisher.addVideoElement(globalVideoElement);

  return { OV, session, publisher };
};

export const connectAndPublish = async (session, publisher, token, cameraName) => {
  console.log(`[OpenVidu] 세션 연결 시작... (이름: ${cameraName})`);
  await session.connect(token, { clientData: cameraName });
  console.log(`[OpenVidu] Publisher publish 시작...`);
  await session.publish(publisher);
  console.log(`[OpenVidu] Publisher publish 완료`);
};

export const disconnectSession = (session, cameraId = '') => {
  if (session) {
    console.log(`[OpenVidu] 세션 연결 해제... (${cameraId})`);
    session.disconnect();
    console.log(`[OpenVidu] 세션 연결 해제 완료`);
  }

  // 전역 video element 제거
  if (cameraId) {
    const videoElement = document.getElementById(`openvidu-publisher-${cameraId}`);
    if (videoElement) {
      console.log(`[OpenVidu] Video element 제거 (${cameraId})`);
      videoElement.remove();
    }
  }
};

export const getAvailableCameras = async () => {
  const OV = new OpenVidu();
  const devices = await OV.getDevices();
  return devices.filter((device) => device.kind === 'videoinput');
};
