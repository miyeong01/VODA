import { useEffect, useRef } from 'react';
import { usePublishStore } from '../model/usePublishStore';

/**
 * 전역 비디오 스트림 관리 컴포넌트
 * 화면 전환 시에도 video element를 DOM에 유지하여 스트리밍이 끊기지 않도록 합니다
 */
export function VideoStreamManager() {
  const camera1Ref = useRef(null);
  const camera2Ref = useRef(null);
  const { cameras } = usePublishStore();

  // camera1의 publisher를 video element에 연결
  useEffect(() => {
    const publisher = cameras.camera1?.publisher;
    if (publisher && camera1Ref.current) {
      publisher.addVideoElement(camera1Ref.current);
    }
  }, [cameras.camera1?.publisher]);

  // camera2의 publisher를 video element에 연결
  useEffect(() => {
    const publisher = cameras.camera2?.publisher;
    if (publisher && camera2Ref.current) {
      publisher.addVideoElement(camera2Ref.current);
    }
  }, [cameras.camera2?.publisher]);

  return (
    <div style={{ position: 'absolute', left: '-9999px', top: '-9999px' }}>
      <video ref={camera1Ref} autoPlay playsInline muted id="camera1-stream" />
      <video ref={camera2Ref} autoPlay playsInline muted id="camera2-stream" />
    </div>
  );
}
