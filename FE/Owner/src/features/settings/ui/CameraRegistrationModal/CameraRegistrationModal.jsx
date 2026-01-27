import { useState } from 'react';
import './CameraRegistrationModal.css';

function CameraRegistrationModal({ isOpen, onClose, onSave }) {
  const [role, setRole] = useState('KIOSK');
  const [customName, setCustomName] = useState('');
  const [url, setUrl] = useState('');

  const handleSave = async () => {
    if (!customName.trim()) {
      alert('카메라 이름을 입력해주세요.');
      return;
    }

    const cameraData = {
      role,
      customName: customName.trim(),
    };

    if (url.trim()) {
      cameraData.url = url.trim();
    }

    try {
      await onSave?.(cameraData);
      handleClose();
    } catch (error) {
      console.error(error);
    }
  };

  const handleClose = () => {
    setRole('KIOSK');
    setCustomName('');
    setUrl('');
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={handleClose}>
      <div className="camera-register-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3 className="modal-title">카메라 등록</h3>
          <button className="modal-close-btn" onClick={handleClose} aria-label="닫기">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M15 5L5 15M5 5l10 10" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
            </svg>
          </button>
        </div>

        <div className="modal-body">
          <div className="input-group">
            <label className="input-label" htmlFor="camera-role">카메라 역할</label>
            <select
              id="camera-role"
              className="camera-select"
              value={role}
              onChange={(e) => setRole(e.target.value)}
            >
              <option value="KIOSK">키오스크</option>
              <option value="MAIN_HALL">매장 전체</option>
            </select>
          </div>

          <div className="input-group">
            <label className="input-label" htmlFor="camera-name">카메라 이름</label>
            <input
              id="camera-name"
              type="text"
              className="camera-input"
              value={customName}
              onChange={(e) => setCustomName(e.target.value)}
              placeholder="예: 1층 입구 키오스크"
            />
          </div>

          <div className="input-group">
            <label className="input-label" htmlFor="camera-url">스트리밍 URL (선택)</label>
            <input
              id="camera-url"
              type="text"
              className="camera-input"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="예: rtsp://192.168.0.10..."
            />
          </div>
        </div>

        <div className="modal-footer">
          <button className="btn-cancel" onClick={handleClose}>취소</button>
          <button className="btn-save" onClick={handleSave} disabled={!customName.trim()}>
            등록하기
          </button>
        </div>
      </div>
    </div>
  );
}

export default CameraRegistrationModal;
