import React, { useEffect, useRef, useState, useCallback } from 'react';
import { OpenVidu } from 'openvidu-browser';

/**
 * AI Viewer Page
 *
 * OpenVidu 세션에 접속하여 모든 스트림을 구독하고,
 * 프레임을 캡처하여 FastAPI WebSocket으로 전송합니다.
 */
const AiViewerPage = () => {
  // 상태 관리
  const [sessionId, setSessionId] = useState('');
  const [token, setToken] = useState('');
  const [cameraRole, setCameraRole] = useState('MAIN_HALL'); // URL에서 받은 카메라 역할
  const [isConnected, setIsConnected] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);
  const [subscribers, setSubscribers] = useState([]);
  const [logs, setLogs] = useState([]);
  const [frameStats, setFrameStats] = useState({});

  // Refs
  const openViduRef = useRef(null);
  const sessionRef = useRef(null);
  const wsRef = useRef(null);
  const captureIntervalRef = useRef(null);
  const videoRefs = useRef({});
  const canvasRefs = useRef({});

  // 로그 추가 함수
  const addLog = useCallback((message, type = 'info') => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs((prev) => [...prev.slice(-100), { timestamp, message, type }]);
    console.log(`[${type.toUpperCase()}] ${message}`);
  }, []);

  // URL 파라미터 파싱
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const sid = params.get('sessionId') || '';
    const tok = params.get('token') || '';
    const role = params.get('cameraRole') || params.get('cameras');

    setSessionId(sid);
    setToken(tok);

    // cameraRole 파라미터가 없어도 Multi-Stream 환경에서는 Metadata를 사용하므로 허용
    if (!role) {
      addLog(`URL에 'cameraRole'이 없으므로 스트림 메타데이터를 따릅니다.`, 'info');
    } else {
      setCameraRole(role);
    }

    addLog(`=== AI Viewer 초기화 ===`);
    addLog(`sessionId: ${sid}`);
    addLog(`token: ${tok ? tok.substring(0, 50) + '...' : 'EMPTY!'}`);
    addLog(`cameraRole: ${role || 'MAIN_HALL (기본값)'}`);

    if (!tok) {
      addLog('ERROR: 토큰이 없습니다! URL을 확인하세요.', 'error');
    }
  }, [addLog]);

  /**
   * WebSocket 연결 초기화
   */
  const initWebSocket = useCallback(() => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      addLog('WebSocket 이미 연결됨');
      return;
    }

    const wsUrl = `ws://localhost:8000/ws/frame`;
    addLog(`WebSocket 연결 시도: ${wsUrl}`);

    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      addLog('WebSocket 연결 성공!', 'success');
      setWsConnected(true);
    };

    ws.onclose = (e) => {
      addLog(`WebSocket 연결 종료: code=${e.code}`, 'warn');
      setWsConnected(false);
    };

    ws.onerror = (error) => {
      addLog(`WebSocket 오류 발생`, 'error');
      console.error('WebSocket error:', error);
    };

    wsRef.current = ws;
  }, [addLog]);

  /**
   * stream.connection.data에서 cameraRole 파싱
   */
  const parseCameraRole = (connectionData) => {
    try {
      if (!connectionData) return 'UNKNOWN';
      const data = JSON.parse(connectionData);
      return data.cameraRole || data.role || 'UNKNOWN';
    } catch (e) {
      if (connectionData.includes('KIOSK')) return 'KIOSK';
      if (connectionData.includes('MAIN_HALL')) return 'MAIN_HALL';
      return 'UNKNOWN';
    }
  };

  /**
   * 프레임 캡처 및 전송
   */
  const captureAndSendFrame = useCallback(
    (subscriber) => {
      const streamId = subscriber.stream?.streamId;
      if (!streamId) return;

      const video = videoRefs.current[streamId];
      let canvas = canvasRefs.current[streamId];

      if (!video) {
        return;
      }

      if (video.readyState < 2) {
        return; // 비디오가 준비되지 않음
      }

      // canvas가 없으면 생성
      if (!canvas) {
        canvas = document.createElement('canvas');
        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;
        canvasRefs.current[streamId] = canvas;
      }

      const ctx = canvas.getContext('2d');
      if (!ctx) return;

      try {
        // 캔버스 크기를 비디오 크기에 맞춤
        if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {
          canvas.width = video.videoWidth || 640;
          canvas.height = video.videoHeight || 480;
        }

        // 비디오 프레임을 캔버스에 그림
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        // 캔버스를 Base64 JPEG로 변환
        const base64Image = canvas.toDataURL('image/jpeg', 0.7);

        // [핵심 수정] URL 파라미터가 아닌, 스트림 메타데이터에서 Role 추출
        const connectionData = subscriber.stream?.connection?.data;
        // parseCameraRole 함수는 컴포넌트 내부에 정의되어 있으나 useCallback 의존성이 아니므로
        // 여기서 직접 동일한 로직을 수행하거나 의존성에 추가해야 함.
        // 안전하게 직접 파싱 로직 수행:
        let currentStreamRole = 'UNKNOWN';
        try {
          if (connectionData) {
            const data = JSON.parse(connectionData);
            currentStreamRole = data.cameraRole || data.role || 'UNKNOWN';
          }
        } catch (e) {
          if (connectionData && connectionData.includes('KIOSK')) currentStreamRole = 'KIOSK';
          else if (connectionData && connectionData.includes('MAIN_HALL')) currentStreamRole = 'MAIN_HALL';
        }

        // 전송할 데이터 구성
        const frameData = {
          sessionId: sessionId,
          cameraRole: currentStreamRole, // 메타데이터 기반 Role 사용
          timestamp: Date.now(),
          image: base64Image,
        };

        // WebSocket으로 전송
        if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
          wsRef.current.send(JSON.stringify(frameData));

          // 통계 업데이트
          setFrameStats((prev) => ({
            ...prev,
            [streamId]: {
              count: (prev[streamId]?.count || 0) + 1,
              lastSent: Date.now(),
              cameraRole: currentStreamRole,
            },
          }));
        }
      } catch (error) {
        console.error('Frame capture error:', error);
      }
    },
    [sessionId]
  );

  /**
   * 프레임 캡처 루프 시작
   */
  const startCaptureLoop = useCallback(() => {
    if (captureIntervalRef.current) {
      clearInterval(captureIntervalRef.current);
    }

    const CAPTURE_INTERVAL = 100; // 10fps

    addLog(`프레임 캡처 루프 시작: ${1000 / CAPTURE_INTERVAL}fps, 구독자 ${subscribers.length}명`);

    captureIntervalRef.current = setInterval(() => {
      subscribers.forEach((subscriber) => {
        captureAndSendFrame(subscriber);
      });
    }, CAPTURE_INTERVAL);
  }, [subscribers, captureAndSendFrame, addLog]);

  /**
   * OpenVidu 세션 접속
   */
  const joinSession = useCallback(async () => {
    if (!sessionId) {
      addLog('세션 ID가 없습니다!', 'error');
      return;
    }
    if (!token) {
      addLog('토큰이 없습니다!', 'error');
      return;
    }

    try {
      addLog('=== OpenVidu 세션 연결 시작 ===');
      addLog(`세션 ID: ${sessionId}`);

      // OpenVidu 객체 생성
      const OV = new OpenVidu();
      OV.enableProdMode();
      openViduRef.current = OV;

      // 세션 생성
      const session = OV.initSession();
      sessionRef.current = session;

      // 스트림 생성 이벤트
      session.on('streamCreated', (event) => {
        const streamId = event.stream.streamId;
        const connectionData = event.stream.connection.data;
        const cameraRole = parseCameraRole(connectionData);

        addLog(`새 스트림 발견: ${streamId}, role=${cameraRole}`, 'success');

        // 스트림 구독
        const subscriber = session.subscribe(event.stream, undefined);

        subscriber.on('videoElementCreated', (e) => {
          addLog(`비디오 요소 생성됨: ${streamId}`);
          const video = e.element;
          video.muted = true;
          video.autoplay = true;
          video.playsInline = true;
          videoRefs.current[streamId] = video;
        });

        subscriber.on('streamPlaying', () => {
          addLog(`스트림 재생 시작: ${streamId}`, 'success');
        });

        setSubscribers((prev) => [...prev, subscriber]);
      });

      // 스트림 종료 이벤트
      session.on('streamDestroyed', (event) => {
        addLog(`스트림 종료: ${event.stream.streamId}`, 'warn');
        delete videoRefs.current[event.stream.streamId];
        delete canvasRefs.current[event.stream.streamId];
        setSubscribers((prev) =>
          prev.filter((sub) => sub.stream?.streamId !== event.stream.streamId)
        );
      });

      // 연결 해제 이벤트
      session.on('sessionDisconnected', (event) => {
        addLog(`세션 연결 해제: ${event.reason}`, 'warn');
        setIsConnected(false);
      });

      // 예외 이벤트
      session.on('exception', (exception) => {
        addLog(`OpenVidu 예외: ${exception.name} - ${exception.message}`, 'error');
      });

      // 연결 생성 이벤트
      session.on('connectionCreated', (event) => {
        addLog(`새 연결: ${event.connection.connectionId}`);
      });

      // 세션 연결 (토큰 디코딩)
      const decodedToken = decodeURIComponent(token);
      addLog(`토큰으로 세션 연결 시도...`);
      addLog(`디코딩된 토큰: ${decodedToken.substring(0, 60)}...`);

      await session.connect(decodedToken, { clientData: 'AI_VIEWER' });

      setIsConnected(true);
      addLog('OpenVidu 세션 연결 성공!', 'success');

      // WebSocket 연결
      initWebSocket();

    } catch (error) {
      addLog(`세션 연결 실패: ${error.name} - ${error.message}`, 'error');
      console.error('Session connection error:', error);
    }
  }, [sessionId, token, addLog, initWebSocket]);

  // 세션 ID와 토큰이 있으면 자동 접속
  useEffect(() => {
    if (sessionId && token && !isConnected) {
      // 약간의 딜레이 후 연결 (React 렌더링 완료 대기)
      const timer = setTimeout(() => {
        joinSession();
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [sessionId, token, isConnected, joinSession]);

  // 구독자가 추가되면 캡처 루프 시작
  useEffect(() => {
    if (subscribers.length > 0 && isConnected && wsConnected) {
      addLog(`구독자 ${subscribers.length}명 감지, 캡처 루프 시작`);
      startCaptureLoop();
    }

    return () => {
      if (captureIntervalRef.current) {
        clearInterval(captureIntervalRef.current);
      }
    };
  }, [subscribers, isConnected, wsConnected, startCaptureLoop, addLog]);

  // 컴포넌트 언마운트 시 정리
  useEffect(() => {
    return () => {
      if (captureIntervalRef.current) {
        clearInterval(captureIntervalRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (sessionRef.current) {
        sessionRef.current.disconnect();
      }
    };
  }, []);

  return (
    <div style={styles.container}>
      {/* 헤더 */}
      <div style={styles.header}>
        <h1 style={styles.title}>VODA AI Viewer</h1>
        <div style={styles.statusContainer}>
          <div style={styles.status}>
            <span
              style={{
                ...styles.statusDot,
                backgroundColor: isConnected ? '#4ade80' : '#ef4444',
              }}
            />
            OpenVidu: {isConnected ? 'Connected' : 'Disconnected'}
          </div>
          <div style={styles.status}>
            <span
              style={{
                ...styles.statusDot,
                backgroundColor: wsConnected ? '#4ade80' : '#ef4444',
              }}
            />
            WebSocket: {wsConnected ? 'Connected' : 'Disconnected'}
          </div>
        </div>
      </div>

      {/* 세션 정보 */}
      <div style={styles.infoBox}>
        <p><strong>Session ID:</strong> {sessionId || 'N/A'}</p>
        <p><strong>Token:</strong> {token ? `${token.substring(0, 60)}...` : 'N/A'}</p>
        <p><strong>Subscribers:</strong> {subscribers.length}</p>
      </div>

      {/* 프레임 통계 */}
      {Object.keys(frameStats).length > 0 && (
        <div style={styles.statsBox}>
          <h3>Frame Statistics</h3>
          {Object.entries(frameStats).map(([streamId, stats]) => (
            <div key={streamId} style={styles.statItem}>
              <span>{streamId.substring(0, 12)}... ({stats.cameraRole})</span>
              <span style={{ color: '#4ade80' }}>{stats.count} frames sent</span>
            </div>
          ))}
        </div>
      )}

      {/* 비디오 컨테이너 */}
      <div style={styles.videoContainer}>
        {subscribers.length === 0 ? (
          <div style={styles.noVideo}>
            <p>스트림 대기 중...</p>
            <p style={{ fontSize: '12px', color: '#888' }}>
              Publisher가 송출 중인지 확인하세요
            </p>
          </div>
        ) : (
          subscribers.map((subscriber, index) => {
            const streamId = subscriber.stream?.streamId || `sub-${index}`;
            const cameraRole = parseCameraRole(subscriber.stream?.connection?.data);
            return (
              <div key={streamId} style={styles.videoWrapper}>
                <div style={styles.videoLabel}>
                  {cameraRole} - {streamId.substring(0, 12)}
                </div>
                <video
                  ref={(el) => {
                    if (el && subscriber.stream) {
                      videoRefs.current[streamId] = el;
                      subscriber.addVideoElement(el);
                    }
                  }}
                  autoPlay
                  muted
                  playsInline
                  style={styles.video}
                />
              </div>
            );
          })
        )}
      </div>

      {/* 로그 */}
      <div style={styles.logContainer}>
        <h3>Logs ({logs.length})</h3>
        <div style={styles.logBox}>
          {logs.map((log, index) => (
            <div
              key={index}
              style={{
                ...styles.logItem,
                color:
                  log.type === 'error'
                    ? '#ef4444'
                    : log.type === 'success'
                      ? '#4ade80'
                      : log.type === 'warn'
                        ? '#fbbf24'
                        : '#e5e5e5',
              }}
            >
              [{log.timestamp}] {log.message}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

const styles = {
  container: {
    padding: '20px',
    maxWidth: '1200px',
    margin: '0 auto',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '20px',
    flexWrap: 'wrap',
    gap: '10px',
  },
  title: {
    margin: 0,
    fontSize: '24px',
    color: '#fff',
  },
  statusContainer: {
    display: 'flex',
    gap: '20px',
  },
  status: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    color: '#fff',
  },
  statusDot: {
    width: '12px',
    height: '12px',
    borderRadius: '50%',
  },
  infoBox: {
    backgroundColor: '#2d2d44',
    padding: '15px',
    borderRadius: '8px',
    marginBottom: '20px',
    color: '#fff',
  },
  statsBox: {
    backgroundColor: '#2d2d44',
    padding: '15px',
    borderRadius: '8px',
    marginBottom: '20px',
    color: '#fff',
  },
  statItem: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '8px 0',
    borderBottom: '1px solid #3d3d5c',
  },
  videoContainer: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '15px',
    marginBottom: '20px',
  },
  noVideo: {
    width: '100%',
    padding: '40px',
    textAlign: 'center',
    backgroundColor: '#2d2d44',
    borderRadius: '8px',
    color: '#fff',
  },
  videoWrapper: {
    flex: '1 1 300px',
    maxWidth: '400px',
  },
  videoLabel: {
    backgroundColor: '#4338ca',
    padding: '8px 12px',
    borderRadius: '4px 4px 0 0',
    fontSize: '12px',
    color: '#fff',
  },
  video: {
    width: '100%',
    backgroundColor: '#000',
    borderRadius: '0 0 4px 4px',
    display: 'block',
  },
  logContainer: {
    marginTop: '20px',
    color: '#fff',
  },
  logBox: {
    backgroundColor: '#1a1a2e',
    padding: '15px',
    borderRadius: '8px',
    maxHeight: '300px',
    overflowY: 'auto',
    fontFamily: 'monospace',
    fontSize: '12px',
  },
  logItem: {
    padding: '3px 0',
    borderBottom: '1px solid #2d2d44',
  },
};

export default AiViewerPage;
