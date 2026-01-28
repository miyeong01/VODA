import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CallButton } from '@/widgets/call-button';
import { MismatchModal } from '@/features/cart-mismatch';
// TODO: 백엔드 API 연동 완료 후 주석 해제
// import { processPayment } from '@/features/payment';
import styles from './ProductScanPage.module.css';

export function ProductScanPage() {
  const navigate = useNavigate();
  const [inputValue, setInputValue] = useState('');
  const [cartItems, setCartItems] = useState([]);

  // TODO: 관리자와 대화중 상태 (RTC 연동 후 구현)
  const [isConnectedToAdmin, setIsConnectedToAdmin] = useState(false);

  // 불일치 모달 상태
  const [showMismatchModal, setShowMismatchModal] = useState(false);
  // TODO: AI 분석 데이터 연동하여 실제 누락 상품 정보 받아오기
  const [mismatchedProduct, setMismatchedProduct] = useState({ name: '월드콘', quantity: 1 });

  // 장바구니에 상품 추가
  const handleAddItem = () => {
    if (!inputValue.trim()) return;

    // 이미 있는 상품인지 확인
    const existingIndex = cartItems.findIndex(
      (item) => item.name === inputValue.trim()
    );

    if (existingIndex !== -1) {
      // 기존 상품 수량 증가
      const newItems = [...cartItems];
      newItems[existingIndex].quantity += 1;
      setCartItems(newItems);
    } else {
      // 새 상품 추가
      // TODO: API에서 상품 정보 조회 (상품 번호 -> 명칭, 가격, 이미지)
      setCartItems([
        ...cartItems,
        {
          id: Date.now(),
          name: inputValue.trim(),
          quantity: 1,
          // TODO: 실제 상품 이미지 URL
          image: null,
        },
      ]);
    }

    setInputValue('');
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

  // TODO: 백엔드 API 연동 완료 후 아래 주석 해제하고 임시 코드 삭제
  // const handlePayment = async () => {
  //   try {
  //     // cartItems를 API 형식으로 변환: {name, count}
  //     const customerItems = cartItems.map((item) => ({
  //       name: item.name,
  //       count: item.quantity,
  //     }));
  //
  //     // TODO: analysisSessionId는 결제시작확인 API 응답에서 받아와야 함
  //     const analysisSessionId = 1; // 임시값
  //
  //     const response = await processPayment(analysisSessionId, customerItems);
  //
  //     if (response.hasMismatch) {
  //       // 불일치 시 mismatchItems로 모달 데이터 설정
  //       // TODO: mismatchItems 배열에서 첫 번째 항목 사용 (또는 전체 표시 로직 구현)
  //       if (response.mismatchItems && response.mismatchItems.length > 0) {
  //         const firstMismatch = response.mismatchItems[0];
  //         setMismatchedProduct({ name: firstMismatch.name, quantity: firstMismatch.count });
  //       }
  //       setShowMismatchModal(true);
  //     } else {
  //       // 일치 시 결제완료 페이지로 이동
  //       navigate('/payment-complete');
  //     }
  //   } catch (error) {
  //     console.error('결제 처리 실패:', error);
  //   }
  // };

  // 임시 코드: API 없이 테스트용 (항상 불일치 모달 표시)
  const handlePayment = () => {
    const hasMismatch = true;

    if (hasMismatch) {
      setShowMismatchModal(true);
    } else {
      navigate('/payment-complete');
    }
  };

  // 모달 닫기 (확인 버튼) - 장바구니 화면 유지
  const handleCloseMismatchModal = () => {
    setShowMismatchModal(false);
  };

  // 결제 진행 (불일치 무시하고 결제)
  const handleProceedPayment = () => {
    setShowMismatchModal(false);
    navigate('/payment-complete'); // TODO: 결제완료 페이지 경로 확인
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
            <input
              type="text"
              className={styles.input}
              placeholder="상품명 입력"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
            />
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
