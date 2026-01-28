import './MessageInput.css';

function MessageInput({ label, value, onChange, placeholder, isLoading, audioUrl }) {
  const handlePlayAudio = () => {
    if (audioUrl) {
      const audio = new Audio(audioUrl);
      audio.play();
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