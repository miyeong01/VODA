import './CallControls.css';
import { useBidirectionalStore } from '@/features/voice-call';
import { useBidirectionalCall } from '@/features/voice-call/hooks/useBidirectionalCall';

function CallControls({ eventId, onVideoClick }) {
  // 양방향 통화 상태
  const isMuted = useBidirectionalStore((state) => state.isMuted);
  const toggleMute = useBidirectionalStore((state) => state.toggleMute);

  // 통화 종료 훅 (disconnect는 여전히 훅에서 필요)
  const { disconnect } = useBidirectionalCall();

  const handleMuteToggle = () => {
    console.log('[CallControls] 음소거 버튼 클릭 - 현재 상태:', isMuted);
    toggleMute(); // store의 toggleMute 직접 호출
    console.log('[CallControls] toggleMute 호출 완료');
  };

  const handleEndCall = async () => {
    try {
      await disconnect();
      console.log('[CallControls] 통화 종료 완료');
    } catch (error) {
      console.error('[CallControls] 통화 종료 실패:', error);
    }
  };

  const handleVideoClick = () => {
    onVideoClick?.();
    console.log('비디오 보기:', eventId);
  };

  return (
    <div className="call-controls">
      {/* 마이크 on/off 버튼 */}
      <button
        className={`control-btn mic-btn ${isMuted ? 'muted' : ''}`}
        onClick={handleMuteToggle}
        aria-label={isMuted ? '마이크 켜기' : '마이크 끄기'}
        style={{
          background: isMuted
            ? 'linear-gradient(135deg, #ef4444, #dc2626)'
            : 'linear-gradient(135deg, #10b981, #059669)',
          color: '#fff',
        }}
      >
        {isMuted ? (
          // 마이크 꺼짐 아이콘
          <svg
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M3 3L21 21M15 9.34V6C15 4.34315 13.6569 3 12 3C10.8224 3 9.80325 3.67852 9.3122 4.66593M12 19V22M8 22H16M12 15C9.79086 15 8 13.2091 8 11V9M16 11C16 13.2091 14.2091 15 12 15M12 15V19"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        ) : (
          // 마이크 켜짐 아이콘
          <svg
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M12 1C10.3431 1 9 2.34315 9 4V12C9 13.6569 10.3431 15 12 15C13.6569 15 15 13.6569 15 12V4C15 2.34315 13.6569 1 12 1Z"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <path
              d="M19 10V12C19 15.866 15.866 19 12 19M5 10V12C5 15.866 8.13401 19 12 19M12 19V23M8 23H16"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        )}
      </button>

      {/* 통화 종료 버튼 */}
      <button
        className="control-btn end-call-btn"
        onClick={handleEndCall}
        aria-label="통화 종료"
        style={{
          background: 'linear-gradient(135deg, #ef4444, #dc2626)',
          color: '#fff',
          fontWeight: '600',
        }}
      >
        <svg
          width="24"
          height="24"
          viewBox="0 0 24 24"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <path
            d="M3 9C3 5.68629 5.68629 3 9 3H10C11.1046 3 12 3.89543 12 5V9C12 10.1046 11.1046 11 10 11H6C5.44772 11 5 11.4477 5 12C5 16.4183 8.58172 20 13 20C13.5523 20 14 19.5523 14 19V15C14 13.8954 14.8954 13 16 13H20C21.1046 13 22 13.8954 22 15V16C22 19.3137 19.3137 22 16 22H15C8.37258 22 3 16.6274 3 10V9Z"
            fill="currentColor"
            transform="rotate(135 12 12)"
          />
        </svg>
      </button>

      {/* 비디오 버튼 (사건 ID가 있을 때만 표시) */}
      {eventId && (
        <button
          className="control-btn video-btn"
          onClick={handleVideoClick}
          aria-label="비디오 보기"
          style={{
            background: 'linear-gradient(135deg, #6366f1, #4f46e5)',
            color: '#fff',
          }}
        >
          <svg
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M15 10L19.5528 7.72361C20.2177 7.39116 21 7.87465 21 8.61803V15.382C21 16.1253 20.2177 16.6088 19.5528 16.2764L15 14M5 18H13C14.1046 18 15 17.1046 15 16V8C15 6.89543 14.1046 6 13 6H5C3.89543 6 3 6.89543 3 8V16C3 17.1046 3.89543 18 5 18Z"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
      )}
    </div>
  );
}

export default CallControls;
