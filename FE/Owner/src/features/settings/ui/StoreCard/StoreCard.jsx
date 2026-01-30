import './StoreCard.css';

function StoreCard({ name, address, cameraCount, sessionId, onDelete, isSelected }) {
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
      <span className="store-card-session">세션 ID : {sessionId}</span>
    </div>
  );
}

export default StoreCard;
