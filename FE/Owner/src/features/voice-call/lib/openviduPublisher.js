import { OpenVidu } from 'openvidu-browser';

/**
 * OpenVidu 오디오 발행자 클래스
 * Owner → Kiosk 단방향 음성 전송
 */
class OpenViduAudioPublisher {
  constructor() {
    this.OV = null;
    this.session = null;
    this.publisher = null;
    this.connectionState = 'idle';
    this.isPublishing = false; // 발행 중 여부 추가
  }

  /**
   * OpenVidu 세션 초기화 및 연결
   */
  async connect({ sessionId, token, onConnected, onError }) {
    try {
      this.connectionState = 'connecting';
      console.log('[OpenViduPublisher] 연결 시작:', sessionId);

      this.OV = new OpenVidu();
      this.session = this.OV.initSession();

      await this.session.connect(token);

      this.publisher = await this.OV.initPublisherAsync(undefined, {
        audioSource: undefined,
        videoSource: false,
        publishAudio: true,
        publishVideo: false,
        insertMode: 'APPEND',
        mirror: false,
      });

      this.connectionState = 'connected';
      console.log('[OpenViduPublisher] 연결 성공');

      if (onConnected) onConnected();
      return true;
    } catch (error) {
      this.connectionState = 'disconnected';
      console.error('[OpenViduPublisher] 연결 실패:', error);
      if (onError) onError(error);
      throw error;
    }
  }

  /**
   * 오디오 발행 시작 (Push-to-Talk ON)
   */
  async startPublishing() {
    try {
      if (!this.session || !this.publisher) {
        throw new Error('세션이 연결되지 않았습니다.');
      }

      // 이미 publish 중이면 무시
      if (this.isPublishing) {
        console.log('[OpenViduPublisher] 이미 발행 중');
        return true;
      }

      await this.session.publish(this.publisher);
      this.isPublishing = true;
      console.log('[OpenViduPublisher] 오디오 발행 시작');
      return true;
    } catch (error) {
      console.error('[OpenViduPublisher] 발행 시작 실패:', error);
      throw error;
    }
  }

  /**
   * 오디오 발행 중지 (Push-to-Talk OFF)
   */
  async stopPublishing() {
    try {
      if (!this.session || !this.publisher) {
        console.warn('[OpenViduPublisher] 발행 중지 - 세션 없음');
        return;
      }

      // publish 중이 아니면 무시
      if (!this.isPublishing) {
        console.log('[OpenViduPublisher] 이미 발행 중지 상태');
        return;
      }

      await this.session.unpublish(this.publisher);
      this.isPublishing = false;
      console.log('[OpenViduPublisher] 오디오 발행 중지');
      return true;
    } catch (error) {
      console.error('[OpenViduPublisher] 발행 중지 실패:', error);
      // 에러가 나도 상태는 초기화
      this.isPublishing = false;
      // 에러 무시 (이미 unpublish된 상태일 수 있음)
    }
  }

  /**
   * 마이크 음소거/해제
   */
  setMuted(muted) {
    if (this.publisher) {
      this.publisher.publishAudio(!muted);
      console.log('[OpenViduPublisher] 마이크:', muted ? '음소거' : '활성');
    }
  }

  /**
   * 연결 해제 및 리소스 정리
   */
  async disconnect() {
    try {
      console.log('[OpenViduPublisher] 연결 해제 시작');

      if (this.publisher) {
        const mediaStream = this.publisher.stream?.getMediaStream();
        if (mediaStream) {
          mediaStream.getTracks().forEach((track) => track.stop());
        }
      }

      if (this.session) {
        this.session.disconnect();
      }

      this.OV = null;
      this.session = null;
      this.publisher = null;
      this.connectionState = 'idle';
      this.isPublishing = false;

      console.log('[OpenViduPublisher] 연결 해제 완료');
      return true;
    } catch (error) {
      console.error('[OpenViduPublisher] 연결 해제 실패:', error);
      throw error;
    }
  }

  getConnectionState() {
    return this.connectionState;
  }

  isConnected() {
    return this.connectionState === 'connected' && this.session !== null;
  }
}

export default OpenViduAudioPublisher;
