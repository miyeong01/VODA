import { useState, useEffect } from 'react';
import { useCreateStore } from '../../hooks/useCreateStore';
import './StoreRegistrationModal.css';

function StoreRegistrationModal({ isOpen, onClose, onSuccess }) {
  // 필수 필드만
  const [name, setName] = useState('');
  const [location, setLocation] = useState('');

  const { mutate: createStore, isPending } = useCreateStore();

  // 다음 우편번호 스크립트 로드
  useEffect(() => {
    const script = document.createElement('script');
    script.src = '//t1.daumcdn.net/mapjsapi/bundle/postcode/prod/postcode.v2.js';
    script.async = true;
    document.body.appendChild(script);
    return () => {
      document.body.removeChild(script);
    };
  }, []);

  // 모달이 열릴 때마다 초기화
  useEffect(() => {
    if (isOpen) {
      setName('');
      setLocation('');
    }
  }, [isOpen]);

  // 주소 검색 핸들러
  const handleAddressSearch = () => {
    new window.daum.Postcode({
      oncomplete: (data) => {
        const address = data.roadAddress || data.jibunAddress;
        setLocation(address);
      },
    }).open();
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    // 필수 필드 검증
    if (!name.trim()) {
      alert('점포명을 입력해주세요.');
      return;
    }
    if (!location.trim()) {
      alert('점포 위치를 입력해주세요.');
      return;
    }

    // API 요청 데이터 구성 (필수 필드만)
    const storeData = {
      name: name.trim(),
      location: location.trim(),
    };

    // API 호출
    createStore(storeData, {
      onSuccess: (data) => {
        alert('점포가 성공적으로 등록되었습니다.');
        onSuccess?.(data);
        onClose();
      },
      onError: (error) => {
        const message = error.response?.data?.message || '점포 등록에 실패했습니다.';
        alert(message);
      },
    });
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Escape') {
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="store-registration-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-content">
          <form onSubmit={handleSubmit} onKeyDown={handleKeyDown}>
            <div className="form-fields">
              {/* 점포명 */}
              <div className="input-group">
                <div className="input-icon">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    <path d="M2 17L12 22L22 17" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    <path d="M2 12L12 17L22 12" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  </svg>
                </div>
                <label className="input-label">점포명</label>
                <input
                  type="text"
                  className="text-input"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder=""
                />
              </div>

              {/* 점포 위치 */}
              <div className="input-group">
                <div className="input-icon">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M21 10C21 17 12 23 12 23C12 23 3 17 3 10C3 7.61305 3.94821 5.32387 5.63604 3.63604C7.32387 1.94821 9.61305 1 12 1C14.3869 1 16.6761 1.94821 18.364 3.63604C20.0518 5.32387 21 7.61305 21 10Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    <path d="M12 13C13.6569 13 15 11.6569 15 10C15 8.34315 13.6569 7 12 7C10.3431 7 9 8.34315 9 10C9 11.6569 10.3431 13 12 13Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  </svg>
                </div>
                <label className="input-label">점포 위치</label>
                <div className="input-with-button">
                  <input
                    type="text"
                    className="text-input"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    placeholder="주소 검색을 눌러주세요"
                    readOnly
                  />
                  <button type="button" className="btn-search" onClick={handleAddressSearch}>
                    검색
                  </button>
                </div>
              </div>
            </div>

            <div className="modal-footer">
              <button type="button" className="btn-cancel" onClick={onClose}>
                취소
              </button>
              <button type="submit" className="btn-submit" disabled={isPending}>
                {isPending ? '등록 중...' : '점포 등록'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default StoreRegistrationModal;
