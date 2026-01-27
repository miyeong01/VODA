import { useState, useEffect } from 'react';
import './CameraNameEditModal.css';

function CameraNameEditModal({ isOpen, onClose, currentName, onSave }) {
  const [cameraName, setCameraName] = useState(currentName || '');

  useEffect(() => {
    if (isOpen) {
      setCameraName(currentName || '');
    }
  }, [isOpen, currentName]);

  const handleSave = async () => {
  if (cameraName.trim()) {
    try {
      await onSave?.(cameraName.trim());
      onClose();
    } catch (error) {
      console.error(error);
    }
  }
};

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      handleSave();
    } else if (e.key === 'Escape') {
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="camera-name-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3 className="modal-title">카메라 이름 변경</h3>
          <button className="modal-close-btn" onClick={onClose} aria-label="닫기">
            <svg
              width="20"
              height="20"
              viewBox="0 0 20 20"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M15 5L5 15M5 5l10 10"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
              />
            </svg>
          </button>
        </div>

        <div className="modal-body">
          <label className="input-label" htmlFor="camera-name-input">
            카메라 이름
          </label>
          <input
            id="camera-name-input"
            type="text"
            className="camera-name-input"
            value={cameraName}
            onChange={(e) => setCameraName(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="카메라 이름을 입력하세요"
            autoFocus
          />
        </div>

        <div className="modal-footer">
          <button className="btn-cancel" onClick={onClose}>
            취소
          </button>
          <button
            className="btn-save"
            onClick={handleSave}
            disabled={!cameraName.trim()}
          >
            저장하기
          </button>
        </div>
      </div>
    </div>
  );
}

export default CameraNameEditModal;
