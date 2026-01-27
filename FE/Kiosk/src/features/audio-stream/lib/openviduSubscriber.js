import { OpenVidu } from 'openvidu-browser';

/**
 * OpenVidu 오디오 구독자 클래스
 * Owner → Kiosk 단방향 음성 수신
 */
class OpenViduAudioSubscriber {
  constructor() {
    this.OV = null;
    this.session = null;
    this.subscriber = null;
    this.connectionState = 'idle';
    this.audioElement = null;
  }

  async connect({ sessionId, token, onStreamCreated, onStreamDestroyed, onError }) {
    try {
      this.connectionState = 'connecting';
      console.log('[OpenViduSubscriber] 연결 시작:', sessionId);

      this.OV = new OpenVidu();
      this.session = this.OV.initSession();

      this.session.on('streamCreated', (event) => {
        console.log('[OpenViduSubscriber] 스트림 생성됨:', event.stream);

        if (event.stream.hasAudio) {
          if (!this.audioElement) {
            this.audioElement = document.createElement('audio');
            this.audioElement.autoplay = true;
            this.audioElement.id = 'remote-audio';
            document.body.appendChild(this.audioElement);
          }

          this.subscriber = this.session.subscribe(event.stream, 'remote-audio');

          this.connectionState = 'connected';
          console.log('[OpenViduSubscriber] 오디오 구독 시작');

          if (onStreamCreated) onStreamCreated(this.subscriber);
        }
      });

      this.session.on('streamDestroyed', (event) => {
        console.log('[OpenViduSubscriber] 스트림 종료됨');
        if (onStreamDestroyed) onStreamDestroyed(event);
      });

      await this.session.connect(token);
      console.log('[OpenViduSubscriber] 세션 연결 완료');

      return true;
    } catch (error) {
      this.connectionState = 'disconnected';
      console.error('[OpenViduSubscriber] 연결 실패:', error);
      if (onError) onError(error);
      throw error;
    }
  }

  setVolume(volume) {
    if (this.audioElement) {
      this.audioElement.volume = Math.max(0, Math.min(1, volume));
      console.log('[OpenViduSubscriber] 볼륨:', volume);
    }
  }

  setMuted(muted) {
    if (this.audioElement) {
      this.audioElement.muted = muted;
      console.log('[OpenViduSubscriber] 음소거:', muted);
    }
  }

  async disconnect() {
    try {
      console.log('[OpenViduSubscriber] 연결 해제 시작');

      if (this.audioElement && this.audioElement.parentNode) {
        this.audioElement.parentNode.removeChild(this.audioElement);
        this.audioElement = null;
      }

      if (this.session) {
        this.session.disconnect();
      }

      this.OV = null;
      this.session = null;
      this.subscriber = null;
      this.connectionState = 'idle';

      console.log('[OpenViduSubscriber] 연결 해제 완료');
      return true;
    } catch (error) {
      console.error('[OpenViduSubscriber] 연결 해제 실패:', error);
      throw error;
    }
  }

  getConnectionState() {
    return this.connectionState;
  }

  isConnected() {
    return this.connectionState === 'connected' && this.session !== null;
  }

  isReceiving() {
    return this.subscriber !== null;
  }
}

export default OpenViduAudioSubscriber;
