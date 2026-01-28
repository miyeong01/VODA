import { useRef, useEffect } from 'react';
import './MessageInput.css';

function MessageInput({ label, value, onChange, placeholder, isLoading, audioUrl }) {
  const audioRef = useRef(null);

  // audioUrl이 변경될 때 Audio 객체의 src 업데이트
  useEffect(() => {
    if (!audioRef.current) {
      audioRef.current = new Audio();
    }

    if (audioUrl) {
      audioRef.current.src = audioUrl;
    }

    // 컴포넌트 언마운트 시 오디오 정리
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.src = '';
      }
    };
  }, [audioUrl]);

  const handlePlayAudio = () => {
    if (audioRef.current && audioUrl) {
      console.log('재생할 오디오 URL:', audioUrl);
      audioRef.current.currentTime = 0;
      audioRef.current.play().catch((error) => {
        console.error('오디오 재생 실패:', error);
        console.error('URL:', audioUrl);
      });
    }
  };

  return (
    <div className="message-input">
      <label className="message-input-label">{label}</label>
      <input
        type="text"
        className="message-input-field"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
      />
      <div className="message-input-status">
        {isLoading && <i className="fa-solid fa-rotate-right tts-loading-icon" />}
        {!isLoading && audioUrl && (
          <button className="tts-play-button" onClick={handlePlayAudio} title="음성 미리듣기">
            <i className="fa-solid fa-volume-high" />
          </button>
        )}
      </div>
    </div>
  );
}

export default MessageInput;