import { OpenVidu } from 'openvidu-browser';

export const createPublisher = async (videoSource = undefined, cameraId = '') => {
  const OV = new OpenVidu();
  const session = OV.initSession();

  // 세션 예외 처리 (일부 타이밍 이슈 에러 무시)
  session.on('exception', (exception) => {
    // participantLeft/participantEvicted 타이밍 이슈는 무시
    if (
      exception.message?.includes('unknown when') ||
      exception.message?.includes('participantLeft') ||
      exception.message?.includes('participantEvicted')
    ) {
      console.warn(`[OpenVidu] 무시된 타이밍 에러 (${cameraId}):`, exception.message);
      return;
    }
    console.error(`[OpenVidu] Session exception (${cameraId}):`, exception);
  });

  const publisher = await OV.initPublisherAsync(undefined, {
    audioSource: false,
    videoSource: videoSource,
    publishAudio: false,
    publishVideo: true,
    resolution: '1280x720',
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
    globalVideoElement.style.width = '1280px';
    globalVideoElement.style.height = '720px';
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
  // JSON 문자열로 전송하여 Owner/AI Viewer에서 파싱 용이하게
  // Owner는 { name: ... }, AI Viewer는 { cameraRole: ... } 형태를 기대함
  await session.connect(token, JSON.stringify({
    name: cameraName,           // Owner의 parseConnectionData가 사용
    cameraRole: cameraName      // AI Viewer가 사용
  }));
  console.log(`[OpenVidu] Publisher publish 시작...`);
  await session.publish(publisher);
  console.log(`[OpenVidu] Publisher publish 완료`);
};

export const disconnectSession = async (session, cameraId = '') => {
  if (session) {
    console.log(`[OpenVidu] 세션 연결 해제... (${cameraId})`);

    try {
      // 세션 연결 해제 (비동기 처리 가능)
      session.disconnect();

      // 세션이 완전히 정리될 시간 확보
      await new Promise((resolve) => setTimeout(resolve, 100));

      console.log(`[OpenVidu] 세션 연결 해제 완료`);
    } catch (err) {
      console.warn(`[OpenVidu] 세션 연결 해제 중 에러 (무시됨):`, err);
    }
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
