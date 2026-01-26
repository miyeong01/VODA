import { useState, useEffect, useRef } from 'react';
import { useGetStores, useSelectedStore } from '@/features/store';

function StoreSelector() {
  const [isOpen, setIsOpen] = useState(false);
  const ref = useRef(null);

  // 점포 목록 조회
  const { data: stores = [], isLoading } = useGetStores();

  // 선택된 점포 상태 관리
  const { selectedStoreId, setSelectedStore } = useSelectedStore();

  // 선택된 점포 객체
  const selectedStore = stores.find((store) => store.storeId === selectedStoreId);

  // 점포 목록이 로드되고 선택된 점포가 없으면 첫 번째 점포 자동 선택
  useEffect(() => {
    if (stores.length > 0 && !selectedStoreId) {
      setSelectedStore(stores[0].storeId);
    }
  }, [stores, selectedStoreId, setSelectedStore]);

  // 드롭다운 외부 클릭 감지
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (ref.current && !ref.current.contains(e.target)) {
        setIsOpen(false);
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isOpen]);

  // 점포 선택 핸들러
  const handleSelectStore = (storeId) => {
    setSelectedStore(storeId);
    setIsOpen(false);
  };

  if (isLoading) {
    return (
      <div className="store-selector">
        <button className="store-selector-btn" disabled>
          <span>로딩 중...</span>
        </button>
      </div>
    );
  }

  if (stores.length === 0) {
    return (
      <div className="store-selector">
        <button className="store-selector-btn" disabled>
          <span>등록된 점포 없음</span>
        </button>
      </div>
    );
  }

  return (
    <div className="store-selector" ref={ref}>
      <button className="store-selector-btn" onClick={() => setIsOpen(!isOpen)}>
        <span>{selectedStore?.name || '점포 선택'}</span>
        <i className="fa-solid fa-angle-down dropdown-arrow"></i>
      </button>

      {isOpen && (
        <div className="store-dropdown">
          {stores.map((store) => (
            <div
              key={store.storeId}
              className={`store-dropdown-item ${store.storeId === selectedStoreId ? 'active' : ''}`}
              onClick={() => handleSelectStore(store.storeId)}
            >
              {store.name}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default StoreSelector;
