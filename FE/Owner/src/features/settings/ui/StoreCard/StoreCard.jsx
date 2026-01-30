import './StoreCard.css';

function StoreCard({ name, address, cameraCount, sessionId, onDelete }) {
  return (
    <div className="store-card-wrapper">
      <div className="store-card">
        <div className="store-card-info">
          <span className="store-card-name">{name}</span>
          <span className="store-card-address">{address}</span>
          <span className="store-card-camera">카메라 {cameraCount}대</span>
        </div>
        <button className="store-card-delete" onClick={onDelete}>
          ×
        </button>
      </div>
      <span className="store-card-session">세션 ID : {sessionId}</span>
    </div>
  );
}

export default StoreCard;
