import { useAudioStore } from '../index';
import './VoiceIndicator.css';

/**
 * 음성 수신 표시 컴포넌트
 * Owner가 말하는 중일 때 표시
 */
function VoiceIndicator() {
  const { isReceiving, isMuted, toggleMute } = useAudioStore();

  if (!isReceiving) {
    return null;
  }

  return (
    <div className="voice-indicator">
      <div className="voice-indicator-content">
        <div className="voice-icon">
          <i className="fa-solid fa-microphone fa-beat"></i>
        </div>
        <div className="voice-text">
          <span className="voice-title">사장님이 말하는 중입니다</span>
          <span className="voice-subtitle">잠시만 기다려주세요</span>
        </div>
      </div>

      <button
        className={`mute-btn ${isMuted ? 'muted' : ''}`}
        onClick={toggleMute}
        aria-label={isMuted ? '음소거 해제' : '음소거'}
      >
        <i className={`fa-solid ${isMuted ? 'fa-volume-xmark' : 'fa-volume-high'}`}></i>
      </button>
    </div>
  );
}

export default VoiceIndicator;
