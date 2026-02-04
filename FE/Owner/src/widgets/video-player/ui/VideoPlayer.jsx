import { useRef, useEffect, forwardRef, useImperativeHandle } from 'react';
import { useVideoControls } from '../hooks/useVideoControls';
import { usePictureInPicture } from '../hooks/usePictureInPicture';
import ProgressBar from './ProgressBar';
import VideoControls from './VideoControls';
import './VideoPlayer.css';

/**
 * 비디오 플레이어 (재사용 가능)
 * @param {string} src - 비디오 소스 URL
 * @param {boolean} loading - 영상 생성 대기 중 여부
 * @param {Array} timePoints - 타임포인트 배열 [{ time: 123, label: '절도 의심', type: 'theft' }]
 * @param {function} onTimePointClick - 타임포인트 클릭 콜백 (optional)
 * @param {string} poster - 썸네일 이미지 URL (optional)
 * @param {React.Ref} ref - 외부에서 seekTo 메서드 접근용 ref
 */
const VideoPlayer = forwardRef(function VideoPlayer({ src, loading = false, timePoints = [], onTimePointClick, poster }, ref) {
  const videoRef = useRef(null);

  // 영상 생성 대기 중일 때 로딩 UI 표시
  if (loading) {
    return (
      <div className="video-player-container">
        <div className="video-wrapper">
          <div className="video-loading-state">
            <div className="spinner"></div>
            <p className="loading-message">영상 생성 중...</p>
            <p className="loading-hint">고객 퇴장 후 영상이 자동 생성됩니다</p>
          </div>
        </div>
      </div>
    );
  }

  // src 변경 시 비디오 다시 로드
  useEffect(() => {
    const video = videoRef.current;
    if (video && src) {
      video.load();
    }
  }, [src]);

  // 비디오 제어
  const {
    isPlaying,
    currentTime,
    duration,
    progress,
    isLoading,
    togglePlayPause,
    seekTo,
    seekByProgress,
    formatTime,
  } = useVideoControls(videoRef);

  // PIP 제어
  const { isPiPActive, isSupported: isPiPSupported, togglePiP } =
    usePictureInPicture(videoRef);

  // 외부에서 seekTo 메서드 접근 가능하게 노출
  useImperativeHandle(ref, () => ({
    seekTo,
  }), [seekTo]);

  // 재생바 클릭 시 시크
  const handleSeek = (progressPercent) => {
    seekByProgress(progressPercent);
  };

  // 마커 클릭 시 해당 시간으로 이동
  const handleMarkerClick = (timePoint) => {
    seekTo(timePoint.time);
    onTimePointClick?.(timePoint);
  };

  return (
    <div className="video-player-container">
      {/* 비디오 엘리먼트 */}
      <div className="video-wrapper">
        <video
          ref={videoRef}
          className="video-element"
          src={src}
          poster={poster}
          onClick={togglePlayPause}
        >
          Your browser does not support the video tag.
        </video>

        {/* 로딩 스피너 */}
        {isLoading && (
          <div className="video-loading">
            <div className="spinner" />
          </div>
        )}

        {/* 재생 오버레이 (일시정지 시 표시) */}
        {!isPlaying && !isLoading && (
          <div className="play-overlay" onClick={togglePlayPause}>
            <button className="play-overlay-btn" aria-label="재생">
              <svg
                width="48"
                height="48"
                viewBox="0 0 48 48"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
              >
                <circle cx="24" cy="24" r="24" fill="rgba(0,0,0,0.6)" />
                <path d="M18 14L34 24L18 34V14Z" fill="white" />
              </svg>
            </button>
          </div>
        )}
      </div>

      {/* 컨트롤 영역 */}
      <div className="video-controls-wrapper">
        {/* 재생바 */}
        <ProgressBar
          progress={progress}
          onSeek={handleSeek}
          timePoints={timePoints}
          duration={duration}
          onMarkerClick={handleMarkerClick}
        />

        {/* 컨트롤 버튼 */}
        <VideoControls
          isPlaying={isPlaying}
          onPlayPause={togglePlayPause}
          currentTime={formatTime(currentTime)}
          duration={formatTime(duration)}
          isPiPActive={isPiPActive}
          onPiPToggle={togglePiP}
          isPiPSupported={isPiPSupported}
        />
      </div>
    </div>
  );
});

export default VideoPlayer;
