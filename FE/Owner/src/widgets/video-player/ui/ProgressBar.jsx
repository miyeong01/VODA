import './ProgressBar.css';

/**
 * 비디오 재생바 + 타임포인트 마커
 * @param {number} progress - 현재 진행률 (0-100%)
 * @param {function} onSeek - 시크 콜백 (progressPercent)
 * @param {Array} timePoints - 타임포인트 배열 [{ time: 123, label: '절도 의심', type: 'theft' }]
 * @param {number} duration - 전체 영상 길이 (초)
 * @param {function} onMarkerClick - 마커 클릭 콜백 (timePoint)
 */
function ProgressBar({ progress, onSeek, timePoints = [], duration, onMarkerClick }) {
  const handleClick = (e) => {
    const progressBar = e.currentTarget;
    const rect = progressBar.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const progressPercent = (clickX / rect.width) * 100;

    onSeek?.(progressPercent);
  };

  // 타임포인트 위치 계산 (%)
  const getMarkerPosition = (timeInSeconds) => {
    if (!duration || duration === 0) return 0;
    return (timeInSeconds / duration) * 100;
  };

  // 타임포인트 타입별 색상
  const getMarkerColor = (type) => {
    switch (type) {
      case 'theft':
        return '#ef4444'; // 빨강
      case 'entry':
        return '#3b82f6'; // 파랑
      case 'payment':
        return '#22c55e'; // 초록
      default:
        return '#f59e0b'; // 주황
    }
  };

  return (
    <div className="progress-bar-container">
      <div className="progress-bar" onClick={handleClick}>
        {/* 배경 바 */}
        <div className="progress-bar-bg" />

        {/* 현재 진행 바 */}
        <div className="progress-bar-fill" style={{ width: `${progress}%` }} />

        {/* 타임포인트 마커 */}
        {timePoints.map((point, index) => (
          <div
            key={index}
            className="time-point-marker"
            style={{
              left: `${getMarkerPosition(point.time)}%`,
              backgroundColor: getMarkerColor(point.type),
            }}
            title={`${point.label} (${Math.floor(point.time)}초)`}
            onClick={(e) => {
              e.stopPropagation();
              onMarkerClick?.(point);
            }}
          />
        ))}

        {/* 현재 위치 핸들 */}
        <div className="progress-handle" style={{ left: `${progress}%` }} />
      </div>
    </div>
  );
}

export default ProgressBar;
