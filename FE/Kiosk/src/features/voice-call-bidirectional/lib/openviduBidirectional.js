import { OpenVidu } from 'openvidu-browser';

/**
 * OpenVidu 양방향 통신 클래스
 * Kiosk ↔ Owner 양방향 음성 통신
 */
class OpenViduBidirectional {
  constructor() {
    this.OV = null;
    this.session = null;
    this.publisher = null;      // 내 음성 송출
    this.subscriber = null;      // 상대방 음성 수신
    this.connectionState = 'idle';
    this.audioElement = null;
  }

  async connect({ sessionId, token, onStreamCreated, onStreamDestroyed, onError }) {
    try {
      this.connectionState = 'connecting';
      console.log('[OpenViduBidirectional] 연결 시작:', sessionId);

      this.OV = new OpenVidu();
      this.session = this.OV.initSession();

      // 상대방 스트림 수신 이벤트
      this.session.on('streamCreated', (event) => {
        console.log('[OpenViduBidirectional] 상대방 스트림 생성:', event.stream);

        if (event.stream.hasAudio) {
          if (!this.audioElement) {
            this.audioElement = document.createElement('audio');
            this.audioElement.autoplay = true;
            this.audioElement.id = 'remote-audio-bidirectional';
            document.body.appendChild(this.audioElement);
          }

          this.subscriber = this.session.subscribe(event.stream, 'remote-audio-bidirectional');
          console.log('[OpenViduBidirectional] 상대방 오디오 구독');

          if (onStreamCreated) onStreamCreated(this.subscriber);
        }
      });

      this.session.on('streamDestroyed', (event) => {
        console.log('[OpenViduBidirectional] 스트림 종료');
        if (onStreamDestroyed) onStreamDestroyed(event);
      });

      // 세션 연결
      await this.session.connect(token);

      // 내 오디오 발행 (양방향이므로 바로 publish)
      this.publisher = await this.OV.initPublisherAsync(undefined, {
        audioSource: undefined,
        videoSource: false,
        publishAudio: true,
        publishVideo: false,
      });

      await this.session.publish(this.publisher);

      this.connectionState = 'connected';
      console.log('[OpenViduBidirectional] 양방향 연결 완료');

      return true;
    } catch (error) {
      this.connectionState = 'failed';
      console.error('[OpenViduBidirectional] 연결 실패:', error);
      if (onError) onError(error);
      throw error;
    }
  }

  /**
   * 내 마이크 음소거/해제
   */
  setMuted(muted) {
    if (this.publisher) {
      this.publisher.publishAudio(!muted);
      console.log('[OpenViduBidirectional] 내 마이크:', muted ? '음소거' : '활성');
    }
  }

  /**
   * 상대방 소리 음소거/해제
   */
  setRemoteMuted(muted) {
    if (this.audioElement) {
      this.audioElement.muted = muted;
      console.log('[OpenViduBidirectional] 상대방 소리:', muted ? '음소거' : '활성');
    }
  }

  /**
   * 볼륨 조절
   */
  setVolume(volume) {
    if (this.audioElement) {
      this.audioElement.volume = Math.max(0, Math.min(1, volume));
    }
  }

  async disconnect() {
    try {
      console.log('[OpenViduBidirectional] 연결 해제 시작');

      if (this.publisher) {
        const mediaStream = this.publisher.stream?.getMediaStream();
        if (mediaStream) {
          mediaStream.getTracks().forEach((track) => track.stop());
        }
      }

      if (this.audioElement && this.audioElement.parentNode) {
        this.audioElement.parentNode.removeChild(this.audioElement);
        this.audioElement = null;
      }

      if (this.session) {
        this.session.disconnect();
      }

      this.OV = null;
      this.session = null;
      this.publisher = null;
      this.subscriber = null;
      this.connectionState = 'idle';

      console.log('[OpenViduBidirectional] 연결 해제 완료');
      return true;
    } catch (error) {
      console.error('[OpenViduBidirectional] 연결 해제 실패:', error);
      throw error;
    }
  }

  isConnected() {
    return this.connectionState === 'connected' && this.session !== null;
  }

  isReceiving() {
    return this.subscriber !== null;
  }
}

export default OpenViduBidirectional;
