import './AlertDetectionModal.css'

function AlertDetectionModal({ isOpen, onConfirm, onLater, type = 'THEFT', message }) {
  if (!isOpen) return null

  // 타입에 따른 기본 메시지
  const defaultMessages = {
    THEFT: '절도 의심행동이 감지되었습니다.',
    MISMATCH: '결제 불일치가 감지되었습니다.',
  }

  const displayMessage = message || defaultMessages[type] || defaultMessages.THEFT

  return (
    <div className="alert-detection-overlay">
      <div className="alert-detection-modal">
        <div className="alert-detection-content">
          <div className="alert-detection-icon">
            <i className="fa-solid fa-exclamation"></i>
          </div>
          <p className="alert-detection-message">{displayMessage}</p>
        </div>

        <div className="alert-detection-actions">
          <button
            className="alert-detection-btn alert-detection-btn-later"
            onClick={onLater}
          >
            나중에
          </button>
          <button
            className="alert-detection-btn alert-detection-btn-confirm"
            onClick={onConfirm}
          >
            확인하기
          </button>
        </div>
      </div>
    </div>
  )
}

export default AlertDetectionModal
