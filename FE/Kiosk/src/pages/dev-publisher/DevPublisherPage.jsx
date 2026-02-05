import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useVideoPublish, usePublishStore, getAvailableCameras } from '@/features/video-publish';
import { useKioskStore } from '@/features/store';
import { api } from '@/shared/api/client';
import styles from './DevPublisherPage.module.css';

function CameraPanel({ cameraId, sessionId }) {
  const containerRef = useRef(null);
  const [devices, setDevices] = useState([]);
  const [selectedDevice, setSelectedDevice] = useState('');

  const {
    publisher,
    isConnected,
    error,
    cameraName,
    initCamera,
    startPublish,
    stopPublish,
    updateCameraName,
  } = useVideoPublish(cameraId, sessionId);

  useEffect(() => {
    getAvailableCameras().then(setDevices);
  }, []);

  // 전역 video element의 위치를 container에 맞춰 조정 (DOM 이동 없이 CSS만 변경)
  useEffect(() => {
    if (publisher && containerRef.current) {
      const videoElement = document.getElementById(`openvidu-publisher-${cameraId}`);
      if (videoElement) {
        const updatePosition = () => {
          const rect = containerRef.current?.getBoundingClientRect();
          if (rect) {
            videoElement.style.display = 'block';
            videoElement.style.left = `${rect.left}px`;
            videoElement.style.top = `${rect.top}px`;
            videoElement.style.width = `${rect.width}px`;
            videoElement.style.height = `${rect.height}px`;
          }
        };

        updatePosition();
        window.addEventListener('resize', updatePosition);
        window.addEventListener('scroll', updatePosition);

        // cleanup: video element 숨기기 (제거하지 않음)
        return () => {
          videoElement.style.display = 'none';
          window.removeEventListener('resize', updatePosition);
          window.removeEventListener('scroll', updatePosition);
        };
      }
    }
  }, [publisher, cameraId]);

  const handleInitCamera = () => {
    initCamera(selectedDevice || undefined);
  };

  return (
    <div className={styles.cameraPanel}>
      <h3>{cameraId}</h3>

      <div className={styles.videoContainer} ref={containerRef}>
        {!publisher && <div className={styles.placeholder}>카메라 미리보기</div>}
      </div>

      <div className={styles.controls}>
        <select
          value={cameraName}
          onChange={(e) => updateCameraName(e.target.value)}
          className={styles.nameInput}
        >
          <option value="KIOSK">KIOSK</option>
          <option value="MAIN_HALL">MAIN_HALL</option>
        </select>

        <select
          value={selectedDevice}
          onChange={(e) => setSelectedDevice(e.target.value)}
          className={styles.deviceSelect}
          disabled={!!publisher}
        >
          <option value="">기본 카메라</option>
          {devices.map((device) => (
            <option key={device.deviceId} value={device.deviceId}>
              {device.label || `카메라 ${device.deviceId.slice(0, 8)}`}
            </option>
          ))}
        </select>

        <div className={styles.buttons}>
          <button onClick={handleInitCamera} disabled={!!publisher}>
            카메라 시작
          </button>
          <button onClick={startPublish} disabled={!publisher || isConnected}>
            송출 시작
          </button>
          <button onClick={stopPublish} disabled={!isConnected}>
            송출 중지
          </button>
        </div>
      </div>

      <div className={styles.status}>
        상태: {isConnected ? '송출 중' : publisher ? '대기 중' : '초기화 필요'}
      </div>

      {error && <div className={styles.error}>{error}</div>}
    </div>
  );
}

function DevPublisherPage() {
  const navigate = useNavigate();
  const [sessionId, setSessionId] = useState('');  // 빈 값으로 시작
  const { loadCameraNames } = usePublishStore();

  // Kiosk 전역 설정
  const { storeId, setStore } = useKioskStore();
  const [inputStoreId, setInputStoreId] = useState(storeId?.toString() || import.meta.env.VITE_STORE_ID || '1');
  const [isLoading, setIsLoading] = useState(false);

  // 초기 로드 시 Backend API에서 sessionId 조회
  useEffect(() => {
    const fetchSessionId = async () => {
      const targetStoreId = parseInt(inputStoreId, 10);
      if (isNaN(targetStoreId)) return;

      setIsLoading(true);
      try {
        console.log(`[DevPublisher] 세션 ID 조회 중... storeId: ${targetStoreId}`);
        const response = await api.get(`/sessions?storeId=${targetStoreId}`);
        const result = response.data;

        const fetchedSessionId = result.data?.sessionId || result.sessionId;
        console.log('[DevPublisher] 세션 ID 조회 완료:', fetchedSessionId);

        setSessionId(fetchedSessionId);

        // Kiosk Store에 자동 저장
        setStore({
          storeId: targetStoreId,
          sessionId: fetchedSessionId,
          name: `Store ${targetStoreId}`,
        });
        console.log('[DevPublisher] Kiosk Store 초기화 완료');
      } catch (error) {
        console.error('[DevPublisher] 세션 ID 조회 실패:', error);
        alert('세션 ID 조회에 실패했습니다. Backend 서버를 확인하세요.');
      } finally {
        setIsLoading(false);
      }
    };

    loadCameraNames();
    fetchSessionId();
  }, [inputStoreId]);

  const handleStoreIdChange = (e) => {
    const value = e.target.value;
    setInputStoreId(value);
  };

  return (
    <div className={styles.page}>
      <h1>영상 송출 (개발자용)</h1>

      <div className={styles.sessionConfig}>
        <label>
          Store ID:
          <input
            type="number"
            value={inputStoreId}
            onChange={handleStoreIdChange}
            style={{ width: '80px', marginRight: '20px' }}
          />
        </label>
        <label>
          세션 ID:
          <input
            type="text"
            value={sessionId}
            onChange={(e) => setSessionId(e.target.value)}
          />
        </label>
        <div style={{ marginLeft: '20px', display: 'flex', gap: '10px' }}>
          <button onClick={() => navigate('/')}>홈으로</button>
          <button onClick={() => navigate('/communication')}>통화 페이지</button>
          <button onClick={() => navigate('/product-scan')}>상품 스캔</button>
        </div>
      </div>

      <div className={styles.cameraPanels}>
        <CameraPanel cameraId="camera1" sessionId={sessionId} />
        <CameraPanel cameraId="camera2" sessionId={sessionId} />
      </div>
    </div>
  );
}

export default DevPublisherPage;
