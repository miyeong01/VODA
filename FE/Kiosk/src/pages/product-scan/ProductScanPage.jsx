import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { CallButton } from '@/widgets/call-button';
import { MismatchModal } from '@/features/cart-mismatch';
import { processPayment, endPayment } from '@/features/payment';
import { searchItems } from '@/features/item-search/api/searchItems';
import styles from './ProductScanPage.module.css';

export function ProductScanPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const analysisSessionId = location.state?.analysisSessionId;
  const [inputValue, setInputValue] = useState('');
  const [cartItems, setCartItems] = useState([]);
  const [searchResults, setSearchResults] = useState([]);
  const [selectedItem, setSelectedItem] = useState(null);
  const [showDropdown, setShowDropdown] = useState(false);

  // TODO: 관리자와 대화중 상태 (RTC 연동 후 구현)
  const [isConnectedToAdmin, setIsConnectedToAdmin] = useState(false);

  // 입력값 변경 시 상품 검색 API 호출
  useEffect(() => {
    if (!inputValue.trim()) {
      setSearchResults([]);
      setShowDropdown(false);
      return;
    }

    const fetchItems = async () => {
      try {
        const response = await searchItems(inputValue.trim());
        setSearchResults(response.data.items || []);
        setShowDropdown(true);
      } catch (error) {
        console.error('상품 검색 실패:', error);
        setSearchResults([]);
      }
    };

    const debounceTimer = setTimeout(fetchItems, 300);
    return () => clearTimeout(debounceTimer);
  }, [inputValue]);

  // 불일치 모달 상태
  const [showMismatchModal, setShowMismatchModal] = useState(false);
  // TODO: AI 분석 데이터 연동하여 실제 누락 상품 정보 받아오기
  const [mismatchedProduct, setMismatchedProduct] = useState({ name: '월드콘', quantity: 1 });

  // 드롭다운에서 상품 선택
  const handleSelectItem = (item) => {
    setSelectedItem(item);
    setInputValue(item.name);
    setShowDropdown(false);
  };

  // 장바구니에 상품 추가
  const handleAddItem = () => {
    if (!selectedItem) return;

    // 이미 있는 상품인지 확인
    const existingIndex = cartItems.findIndex(
      (item) => item.name === selectedItem.name
    );

    if (existingIndex !== -1) {
      // 기존 상품 수량 증가
      const newItems = [...cartItems];
      newItems[existingIndex].quantity += 1;
      setCartItems(newItems);
    } else {
      // 새 상품 추가
      setCartItems([
        ...cartItems,
        {
          id: Date.now(),
          name: selectedItem.name,
          barcode: selectedItem.barcode,
          quantity: 1,
          image: null,
        },
      ]);
    }

    setInputValue('');
    setSelectedItem(null);
  };

  // Enter 키로 추가
  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      handleAddItem();
    }
  };

  // 수량 증가
  const handleIncrease = (id) => {
    setCartItems(
      cartItems.map((item) =>
        item.id === id ? { ...item, quantity: item.quantity + 1 } : item
      )
    );
  };

  // 수량 감소
  const handleDecrease = (id) => {
    setCartItems(
      cartItems.map((item) =>
        item.id === id && item.quantity > 1
          ? { ...item, quantity: item.quantity - 1 }
          : item
      )
    );
  };

  // 상품 삭제
  const handleDelete = (id) => {
    setCartItems(cartItems.filter((item) => item.id !== id));
  };

  // 뒤로가기
  const handleBack = () => {
    navigate('/');
  };

  // 결제 처리
  const handlePayment = async () => {
    // ========== [AI 연동 후] 아래 주석 해제 (시작) ==========
    // try {
    //   const customerItems = cartItems.map((item) => ({
    //     name: item.name,
    //     count: item.quantity,
    //   }));
    //   const response = await processPayment(analysisSessionId, customerItems);
    //   if (response.data.hasMismatch) {
    //     if (response.data.mismatchItems && response.data.mismatchItems.length > 0) {
    //       const firstMismatch = response.data.mismatchItems[0];
    //       setMismatchedProduct({ name: firstMismatch.name, quantity: firstMismatch.aiCount });
    //     }
    //     setShowMismatchModal(true);
    //   } else {
    //     await endPayment(analysisSessionId, false);
    //     navigate('/payment-complete');
    //   }
    // } catch (error) {
    //   console.error('결제 처리 실패:', error);
    // }
    // ========== [AI 연동 후] 주석 해제 (끝) ==========

    // ========== [AI 연동 후] 아래 임시 코드 삭제 (시작) ==========
    setMismatchedProduct({ name: '테스트 상품', quantity: 1 });
    setShowMismatchModal(true);
    // ========== [AI 연동 후] 임시 코드 삭제 (끝) ==========
  };

  // 모달 닫기 (확인 버튼) - 장바구니 화면 유지
  const handleCloseMismatchModal = () => {
    setShowMismatchModal(false);
  };

  // 결제 진행 (불일치 무시하고 결제)
  const handleProceedPayment = async () => {
    // ========== [AI 연동 후] 아래 주석 해제 (시작) ==========
    /*
    try {
      // confirmPayment API는 백엔드에서 제거됨 -> 로컬 상태나 endPayment만 호출
      // 불일치(true) 상태로 종료 처리
      await endPayment(analysisSessionId, true);
      setShowMismatchModal(false);
      navigate('/payment-complete');
    } catch (error) {
      console.error('결제 확인 실패:', error);
    }
    */
    // ========== [AI 연동 후] 주석 해제 (끝) ==========

    // ========== [AI 연동 후] 아래 임시 코드 삭제 (시작) ==========
    setShowMismatchModal(false);
    navigate('/payment-complete', {
      state: {
        analysisSessionId,
        hasMismatch: true  // 불일치 무시하고 결제 진행
      }
    });
    // ========== [AI 연동 후] 임시 코드 삭제 (끝) ==========
  };

  return (
    <div className={styles.container}>
      {/* 관리자와 대화중 표시 */}
      {/* TODO: RTC 연동 후 isConnectedToAdmin 상태에 따라 표시 */}
      {isConnectedToAdmin && (
        <div className={styles.adminCallStatus}>
          <span className={styles.soundIcon}>🔊</span>
          <span>관리자와 대화 중입니다....</span>
        </div>
      )}

      <div className={styles.header}>
        <button className={styles.backButton} onClick={handleBack}>
          뒤로가기
        </button>
      </div>

      <div className={styles.mainContent}>
        {/* 왼쪽: 카메라 영역 */}
        <div className={styles.cameraSection}>
          <div className={styles.cameraPlaceholder}>
            {/* TODO: AI 카메라 실시간 탐지 화면 출력 (52.1.1) */}
            <span className={styles.placeholderText}>
              카메라 영역
              <br />
              (AI 카메라 연동 예정)
            </span>
          </div>
        </div>

        {/* 오른쪽: 장바구니 영역 */}
        <div className={styles.cartWrapper}>
          {/* 입력 영역 - 장바구니 위 별도 공간 */}
          <div className={styles.inputArea}>
            <div className={styles.inputWrapper}>
              <input
                type="text"
                className={styles.input}
                placeholder="상품명 검색"
                value={inputValue}
                onChange={(e) => {
                  setInputValue(e.target.value);
                  setSelectedItem(null);
                }}
                onKeyDown={handleKeyDown}
              />
              {showDropdown && searchResults.length > 0 && (
                <ul className={styles.dropdown}>
                  {searchResults.map((item) => (
                    <li
                      key={item.barcode}
                      className={styles.dropdownItem}
                      onClick={() => handleSelectItem(item)}
                    >
                      {item.name}
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <button className={styles.addButton} onClick={handleAddItem}>
              추가
            </button>
          </div>

          {/* 장바구니 목록 */}
          <div className={styles.cartSection}>
            <div className={styles.cartHeader}>장바구니</div>
            <div className={styles.cartList}>
              {cartItems.length === 0 ? (
                <div className={styles.emptyCart}>장바구니가 비어있습니다</div>
              ) : (
                cartItems.map((item) => (
                  <div key={item.id} className={styles.cartItem}>
                    <div className={styles.itemImage}>
                      {item.image ? (
                        <img src={item.image} alt={item.name} />
                      ) : (
                        <div className={styles.noImage}></div>
                      )}
                    </div>
                    <div className={styles.itemName}>{item.name}</div>
                    <div className={styles.quantityControl}>
                      <button
                        className={styles.quantityBtn}
                        onClick={() => handleDecrease(item.id)}
                      >
                        −
                      </button>
                      <span className={styles.quantity}>{item.quantity}</span>
                      <button
                        className={styles.quantityBtn}
                        onClick={() => handleIncrease(item.id)}
                      >
                        +
                      </button>
                    </div>
                    <button
                      className={styles.deleteBtn}
                      onClick={() => handleDelete(item.id)}
                    >
                      <i className="fa-solid fa-trash"></i>
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>

      {/* 하단 버튼 영역 */}
      <div className={styles.buttonSection}>
        <CallButton />
        <button className={styles.paymentButton} onClick={handlePayment}>
          결제하기
        </button>
      </div>

      {/* 불일치 모달 */}
      <MismatchModal
        isOpen={showMismatchModal}
        onClose={handleCloseMismatchModal}
        onProceedPayment={handleProceedPayment}
        mismatchedProduct={mismatchedProduct}
      />
    </div>
  );
}
