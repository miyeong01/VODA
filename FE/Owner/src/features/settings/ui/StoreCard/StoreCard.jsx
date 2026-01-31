import { useState } from 'react';
import './StoreCard.css';

<<<<<<< HEAD
function StoreCard({ name, address, cameraCount, sessionId, onDelete }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(sessionId);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('복사 실패:', err);
    }
  };

=======
function StoreCard({ name, address, cameraCount, sessionId, onDelete, isSelected }) {
>>>>>>> develop
  return (
    <div className="store-card-wrapper">
      <div className={`store-card ${isSelected ? 'store-card--selected' : ''}`}>
        <div className="store-card-info">
          <span className="store-card-name">
            {name}
            {isSelected ? (
              <span className="store-card-badge">현재 선택</span>
            ) : (
              <button className="store-card-delete" onClick={onDelete}>
                ×
              </button>
            )}
          </span>
          <span className="store-card-address">{address}</span>
          <span className="store-card-camera">카메라 {cameraCount}대</span>
        </div>
      </div>
      <div className="store-card-session-row">
        <span className="store-card-session">세션 ID : {sessionId}</span>
        <button className="store-card-copy" onClick={handleCopy} title="복사">
          {copied ? '복사됨' : '복사'}
        </button>
      </div>
    </div>
  );
}

export default StoreCard;
