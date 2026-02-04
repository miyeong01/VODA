import { useEffect } from 'react'
import './CallRequestModal.css'

const AUTO_REJECT_TIMEOUT = 20000 // 20초 (Kiosk 타임아웃과 동기화)

function CallRequestModal({ isOpen, onAccept, onReject }) {
  // 1분간 미응답 시 자동 거절 처리
  useEffect(() => {
    if (!isOpen) return

    const timer = setTimeout(() => {
      onReject()
    }, AUTO_REJECT_TIMEOUT)

    return () => clearTimeout(timer)
  }, [isOpen, onReject])

  if (!isOpen) return null

// 어느 페이지에서든 모달이 뜨게 하려면 나중에 앱 레벨(App.jsx나 Layout)에 모달을 넣고,
// WebSocket으로 호출 알림 받으면 전역 상태(Context나 Zustand 등)로 isOpen을 제어

  return (
    <div className="call-request-overlay">
      <div className="call-request-modal">
        <div className="call-request-content">
          <div className="call-request-icon">
            <i className="fa-solid fa-exclamation"></i>
          </div>
          <p className="call-request-message">고객이 통화를 요청합니다.</p>
        </div>

        <div className="call-request-actions">
          <button
            className="call-request-btn call-request-btn-reject"
            onClick={onReject}
          >
            거절
          </button>
          <button
            className="call-request-btn call-request-btn-accept"
            onClick={onAccept}
          >
            수락
          </button>
        </div>
      </div>
    </div>
  )
}

export default CallRequestModal
