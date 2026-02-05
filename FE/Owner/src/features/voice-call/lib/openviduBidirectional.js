import { OpenVidu } from 'openvidu-browser';

/**
 * OpenVidu 양방향 음성 통화 클래스
 * Owner ↔ Kiosk 실시간 양방향 음성 통신
 */
class OpenViduBidirectional {
  constructor() {
    this.OV = null;
    this.session = null;
    this.publisher = null; // 로컬 오디오 (Owner)
    this.subscriber = null; // 원격 오디오 (Kiosk)
    this.connectionState = 'idle';
    this.audioElement = null; // 원격 오디오 재생용
  }

  /**
   * OpenVidu 세션 초기화 및 양방향 연결
   */
  async connect({ sessionId, token, onConnected, onError, onStreamCreated }) {
    try {
      this.connectionState = 'connecting';
      console.log('[OpenViduBidirectional] 연결 시작:', sessionId);

      this.OV = new OpenVidu();
      this.session = this.OV.initSession();

      // 원격 스트림 수신 리스너 (Kiosk 오디오)
      this.session.on('streamCreated', (event) => {
        console.log('[OpenViduBidirectional] 🎵 원격 스트림 수신:', {
          streamId: event.stream.streamId,
          hasAudio: event.stream.hasAudio,
          hasVideo: event.stream.hasVideo,
          connection: event.stream.connection.connectionId
        });

        // Subscriber 생성
        this.subscriber = this.session.subscribe(event.stream, undefined);

        // MediaStream이 준비될 때까지 polling
        const setupAudioElement = () => {
          const mediaStream = this.subscriber?.stream?.getMediaStream();
          console.log('[OpenViduBidirectional] 🔍 MediaStream 확인:', mediaStream);

          if (!mediaStream) {
            console.log('[OpenViduBidirectional] ⏳ MediaStream 대기 중...');
            setTimeout(setupAudioElement, 100);
            return;
          }

          console.log('[OpenViduBidirectional] 🎧 MediaStream 준비됨!');

          // 기존 오디오 엘리먼트 정리
          this.removeAudioElement();

          // 오디오 엘리먼트 생성 및 DOM 추가
          this.audioElement = document.createElement('audio');
          this.audioElement.id = 'remote-audio-bidirectional-owner';
          this.audioElement.srcObject = mediaStream;
          this.audioElement.autoplay = true;
          this.audioElement.playsInline = true;
          this.audioElement.volume = 1.0;
          document.body.appendChild(this.audioElement);

          // 명시적으로 play() 호출 (브라우저 자동재생 정책 대응)
          this.audioElement.play()
            .then(() => {
              console.log('[OpenViduBidirectional] ✅ 원격 오디오 재생 시작');
            })
            .catch((err) => {
              console.error('[OpenViduBidirectional] ❌ 오디오 재생 실패 (자동재생 정책):', err);
              // 사용자 상호작용 후 재생 시도를 위해 이벤트 리스너 추가
              const playOnInteraction = () => {
                this.audioElement?.play().catch(console.error);
                document.removeEventListener('click', playOnInteraction);
              };
              document.addEventListener('click', playOnInteraction);
            });

          console.log('[OpenViduBidirectional] ✅ 원격 오디오 구독 완료 - srcObject 설정됨');
        };

        // 약간의 딜레이 후 MediaStream 확인 시작
        setTimeout(setupAudioElement, 100);

        if (onStreamCreated) {
          onStreamCreated(this.subscriber);
        }
      });

      // 스트림 제거 리스너
      this.session.on('streamDestroyed', (event) => {
        console.log('[OpenViduBidirectional] 원격 스트림 종료');
        this.removeAudioElement();
      });

      // 세션 연결
      await this.session.connect(token);
      console.log('[OpenViduBidirectional] 세션 연결 성공');

      // Publisher 생성 (로컬 오디오만)
      console.log('[OpenViduBidirectional] 🎤 마이크 권한 요청 중...');
      this.publisher = await this.OV.initPublisherAsync(undefined, {
        audioSource: undefined,
        videoSource: false,
        publishAudio: true,
        publishVideo: false,
        insertMode: 'APPEND',
        mirror: false,
        // 에코 캔슬레이션 비활성화 (가까운 거리 통화 시 소리 씹힘 방지)
        filter: {
          type: 'GStreamerFilter',
          options: { command: 'identity' }
        }
      });

      // 오디오 트랙의 에코/노이즈 처리 비활성화
      try {
        const localAudioTrack = this.publisher.stream.getMediaStream().getAudioTracks()[0];
        if (localAudioTrack && localAudioTrack.applyConstraints) {
          await localAudioTrack.applyConstraints({
            echoCancellation: false,
            noiseSuppression: false,
            autoGainControl: false
          });
          console.log('[OpenViduBidirectional] ✅ 에코 캔슬레이션 비활성화됨');
        }
      } catch (constraintError) {
        console.warn('[OpenViduBidirectional] ⚠️ 오디오 제약 조건 적용 실패:', constraintError);
      }
      console.log('[OpenViduBidirectional] ✅ 마이크 권한 허용됨');

      // Publisher 발행
      await this.session.publish(this.publisher);

      // 🔍 Publisher 오디오 트랙 확인
      const audioTrack = this.publisher.stream.getMediaStream().getAudioTracks()[0];
      console.log('[OpenViduBidirectional] 로컬 오디오 발행 시작');
      console.log('[OpenViduBidirectional] 🔊 오디오 트랙:', {
        hasAudio: this.publisher.stream.hasAudio,
        audioEnabled: audioTrack?.enabled,
        audioLabel: audioTrack?.label,
        readyState: audioTrack?.readyState
      });

      this.connectionState = 'connected';

      if (onConnected) {
        onConnected();
      }

      return true;
    } catch (error) {
      this.connectionState = 'failed';

      // 마이크 권한 에러 처리
      if (error.name === 'DEVICE_ACCESS_DENIED' || error.name === 'NotAllowedError') {
        console.error('[OpenViduBidirectional] ❌ 마이크 권한이 거부되었습니다:', error);
        const permissionError = new Error('마이크 권한이 필요합니다. 브라우저 설정에서 마이크 접근을 허용해주세요.');
        permissionError.name = 'MICROPHONE_PERMISSION_DENIED';
        permissionError.originalError = error;

        if (onError) {
          onError(permissionError);
        }
        throw permissionError;
      }

      console.error('[OpenViduBidirectional] 연결 실패:', error);

      if (onError) {
        onError(error);
      }

      throw error;
    }
  }

  /**
   * 로컬 마이크 음소거/해제
   */
  setMuted(muted) {
    if (this.publisher) {
      this.publisher.publishAudio(!muted);
      console.log('[OpenViduBidirectional] 로컬 마이크:', muted ? '음소거' : '활성');
    }
  }

  /**
   * 원격 오디오 음소거/해제 (스피커)
   */
  setRemoteMuted(muted) {
    if (this.audioElement) {
      this.audioElement.muted = muted;
      console.log('[OpenViduBidirectional] 원격 오디오:', muted ? '음소거' : '활성');
    }
  }

  /**
   * 원격 오디오 볼륨 조절
   */
  setVolume(volume) {
    if (this.audioElement) {
      this.audioElement.volume = Math.max(0, Math.min(1, volume));
      console.log('[OpenViduBidirectional] 볼륨:', volume);
    }
  }

  /**
   * 오디오 엘리먼트 제거
   */
  removeAudioElement() {
    if (this.audioElement) {
      this.audioElement.pause();
      this.audioElement.srcObject = null;
      if (this.audioElement.parentNode) {
        this.audioElement.parentNode.removeChild(this.audioElement);
      }
      this.audioElement = null;
    }
  }

  /**
   * 연결 해제 및 리소스 정리
   */
  async disconnect() {
    try {
      console.log('[OpenViduBidirectional] 연결 해제 시작');

      // 1. Publisher 미디어 트랙 정리 (마이크 리소스 해제)
      if (this.publisher) {
        const mediaStream = this.publisher.stream?.getMediaStream();
        if (mediaStream) {
          mediaStream.getTracks().forEach((track) => {
            track.stop();
            console.log('[OpenViduBidirectional] Publisher 트랙 정지:', track.kind, track.label);
          });
        }
      }

      // 2. Subscriber 미디어 트랙 정리
      if (this.subscriber) {
        const mediaStream = this.subscriber.stream?.getMediaStream();
        if (mediaStream) {
          mediaStream.getTracks().forEach((track) => {
            track.stop();
            console.log('[OpenViduBidirectional] Subscriber 트랙 정지:', track.kind, track.label);
          });
        }
      }

      // 3. 오디오 엘리먼트 제거
      this.removeAudioElement();

      // 4. 세션 연결 해제
      if (this.session) {
        this.session.disconnect();
      }

      // 5. 상태 초기화
      this.OV = null;
      this.session = null;
      this.publisher = null;
      this.subscriber = null;
      this.connectionState = 'idle';

      console.log('[OpenViduBidirectional] 연결 해제 완료 - 모든 리소스 정리됨');
      return true;
    } catch (error) {
      console.error('[OpenViduBidirectional] 연결 해제 실패:', error);
      throw error;
    }
  }

  /**
   * 연결 상태 확인
   */
  isConnected() {
    return this.connectionState === 'connected' && this.session !== null;
  }

  /**
   * 연결 상태 반환
   */
  getConnectionState() {
    return this.connectionState;
  }
}

export default OpenViduBidirectional;
