import { useState, useEffect, useRef } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { CallButton } from '@/widgets/call-button';
import { MismatchModal } from '@/features/cart-mismatch';
import { BackConfirmModal } from '@/features/back-confirm';
import { processPayment, endPayment } from '@/features/payment';
import useKioskStore from '@/features/store/model/useKioskStore';
import { OpenVidu } from 'openvidu-browser';
import { api } from '@/shared/api/client';
import styles from './ProductScanPage.module.css';

// 이미지 import
import peperoImg from '@/assets/pepero.png';
import oreoImg from '@/assets/oreo.png';
import yegamImg from '@/assets/yegam.png';
import honeyImg from '@/assets/honey.png';

// 하드코딩된 제품 목록 (DB 제품명과 일치시킴)
const PRODUCTS = [
  { id: 1, name: '빼빼로', barcode: '8801234001001', image: peperoImg },
  { id: 2, name: '오레오', barcode: '8801234003003', image: oreoImg },
  { id: 3, name: '예감', barcode: '8801234004004', image: yegamImg },
  { id: 4, name: '허니버터칩', barcode: '8801234002002', image: honeyImg },
];

// VideoElement 컴포넌트 - OpenVidu subscriber를 video에 연결
function VideoElement({ subscriber }) {
  const videoRef = useRef(null);

  useEffect(() => {
    if (subscriber && videoRef.current) {
      subscriber.addVideoElement(videoRef.current);
    }
  }, [subscriber]);

  return (
    <video
      ref={videoRef}
      autoPlay
      playsInline
      muted
      className={styles.cameraVideo}
    />
  );
}

export function ProductScanPage() {
  const navigate = useNavigate();
  const location = useLocation();

  // localStorage를 사용하여 새로고침에도 sessionId 유지
  const [analysisSessionId] = useState(() => {
    const stateId = location.state?.analysisSessionId;
    if (stateId) {
      // location.state에서 받은 sessionId를 localStorage에 저장
      localStorage.setItem('currentAnalysisSessionId', stateId);
      return stateId;
    }
    // state가 없으면 localStorage에서 가져오기
    return localStorage.getItem('currentAnalysisSessionId');
  });

  const [cartItems, setCartItems] = useState([]);

  // sessionId가 없으면 메인 페이지로 리다이렉트
  useEffect(() => {
    if (!analysisSessionId) {
      alert('세션이 만료되었습니다. 처음부터 다시 시작해주세요.');
      navigate('/');
    }
  }, [analysisSessionId, navigate]);

  // TODO: 관리자와 대화중 상태 (RTC 연동 후 구현)
  const [isConnectedToAdmin, setIsConnectedToAdmin] = useState(false);

  // 간단한 WebRTC 스트리밍 (OpenVidu 직접 사용)
  const { sessionId: storeSessionId } = useKioskStore();
  const [kioskStream, setKioskStream] = useState(null);
  const sessionRef = useRef(null);

  useEffect(() => {
    if (!storeSessionId) return;

    const connectStream = async () => {
      try {
        // 1. OpenVidu 세션 생성
        const OV = new OpenVidu();
        const session = OV.initSession();
        sessionRef.current = session;

        // 2. 토큰 받기
        const response = await api.post(`/sessions/${storeSessionId}/connections`, {});
        const token = response.data.data?.token || response.data.token;

        // 3. 스트림 구독
        session.on('streamCreated', (event) => {
          const subscriber = session.subscribe(event.stream, undefined);
          const rawData = event.stream.connection.data;

          // 안전하게 파싱
          let streamName = '알 수 없음';
          try {
            // OpenVidu는 clientData와 serverData를 %/% 로 구분
            const clientPart = rawData.split('%/%')[0];
            const parsed = JSON.parse(clientPart);

            if (parsed.clientData) {
              if (typeof parsed.clientData === 'string') {
                try {
                  const innerParsed = JSON.parse(parsed.clientData);
                  streamName = innerParsed.cameraRole || innerParsed.name || parsed.clientData;
                } catch {
                  streamName = parsed.clientData;
                }
              } else if (typeof parsed.clientData === 'object') {
                streamName = parsed.clientData.cameraRole || parsed.clientData.name || '알 수 없음';
              }
            } else {
              streamName = parsed.cameraRole || parsed.name || '알 수 없음';
            }
          } catch (error) {
            console.warn('[Kiosk] connection.data 파싱 실패:', rawData, error);
            streamName = rawData || '알 수 없음';
          }

          console.log('[Kiosk] 스트림 수신 - raw:', rawData, '/ parsed name:', streamName);

          // KIOSK 카메라만 저장
          if (streamName === 'KIOSK') {
            console.log('[Kiosk] KIOSK 카메라 발견!');
            setKioskStream(subscriber);
          }
        });

        // 4. 연결
        await session.connect(token);
        console.log('[Kiosk] WebRTC 연결 성공');
      } catch (error) {
        console.error('[Kiosk] WebRTC 연결 실패:', error);
      }
    };

    connectStream();

    return () => {
      if (sessionRef.current) {
        sessionRef.current.disconnect();
      }
    };
  }, [storeSessionId]);

  // 불일치 모달 상태
  const [showMismatchModal, setShowMismatchModal] = useState(false);
  // TODO: AI 분석 데이터 연동하여 실제 누락 상품 정보 받아오기
  const [mismatchedProduct, setMismatchedProduct] = useState({ name: '월드콘', quantity: 1 });

  // 뒤로가기 확인 모달 상태
  const [showBackModal, setShowBackModal] = useState(false);

  // 제품 클릭 시 장바구니에 추가
  const handleProductClick = (product) => {
    // 이미 있는 상품인지 확인
    const existingIndex = cartItems.findIndex(
      (item) => item.name === product.name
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
          name: product.name,
          barcode: product.barcode,
          quantity: 1,
          image: product.image,
        },
      ]);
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

  // 뒤로가기 버튼 클릭 (모달 열기)
  const handleBackClick = () => {
    setShowBackModal(true);
  };

  // 뒤로가기 실제 실행
  const handleBackConfirm = async () => {
    setShowBackModal(false);

    // 1. Backend를 통해 AI 절도 탐지 재개 요청
    if (analysisSessionId) {
      try {
        await api.post(`/kiosk/${analysisSessionId}/payment/cancel`);
        console.log('[Kiosk] AI 절도 탐지 재개 성공');
      } catch (error) {
        console.error('[Kiosk] AI 재개 실패 (무시하고 계속):', error);
      }
    }

    // 2. 이전 세션 정리 (메인으로 돌아가면 새 세션 시작)
    localStorage.removeItem('currentAnalysisSessionId');
    console.log('[Kiosk] 뒤로가기 - 세션 정리 완료');
    navigate('/');
  };

  // 결제 처리
  const handlePayment = async () => {
    // sessionId 검증
    if (!analysisSessionId) {
      alert('세션이 만료되었습니다. 처음부터 다시 시작해주세요.');
      navigate('/');
      return;
    }

    try {
      const customerItems = cartItems.map((item) => ({
        name: item.name,
        barcode: item.barcode,
        count: item.quantity,
      }));
      const response = await processPayment(analysisSessionId, customerItems);
      if (response.data.hasMismatch) {
        if (response.data.mismatchItems && response.data.mismatchItems.length > 0) {
          // 모든 불일치 항목 전달
          setMismatchedProduct(response.data.mismatchItems);
        }
        setShowMismatchModal(true);
      } else {
        // sessionId는 OpenVidu sessionId (AI 제어용)
        const sessionId = useKioskStore.getState().sessionId;
        await endPayment(analysisSessionId, sessionId, false);
        // 결제 성공 - localStorage 정리
        localStorage.removeItem('currentAnalysisSessionId');
        navigate('/payment-complete');
      }
    } catch (error) {
      console.error('결제 처리 실패:', error);
      // 404 에러 시 안내
      if (error.response?.status === 404) {
        alert('세션을 찾을 수 없습니다. 처음부터 다시 시작해주세요.');
        localStorage.removeItem('currentAnalysisSessionId');
        navigate('/');
      }
    }
  };

  // 모달 닫기 (확인 버튼) - 장바구니 화면 유지
  const handleCloseMismatchModal = () => {
    setShowMismatchModal(false);
  };

  // 결제 진행 (불일치 무시하고 결제)
  const handleProceedPayment = async () => {
    try {
      // 불일치(true) 상태로 종료 처리
      // sessionId는 OpenVidu sessionId (AI 제어용)
      const sessionId = useKioskStore.getState().sessionId;
      await endPayment(analysisSessionId, sessionId, true);
      setShowMismatchModal(false);
      // 결제 성공 - localStorage 정리
      localStorage.removeItem('currentAnalysisSessionId');
      navigate('/payment-complete', {
        state: {
          analysisSessionId,
          hasMismatch: true
        }
      });
    } catch (error) {
      console.error('결제 확인 실패:', error);
      if (error.response?.status === 404) {
        alert('세션을 찾을 수 없습니다. 처음부터 다시 시작해주세요.');
        localStorage.removeItem('currentAnalysisSessionId');
        navigate('/');
      }
    }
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
        <button className={styles.backButton} onClick={handleBackClick}>
          뒤로가기
        </button>
      </div>

      <div className={styles.mainContent}>
        {/* 왼쪽: 카메라 영역 */}
        <div className={styles.cameraSection}>
          <div className={styles.cameraPlaceholder}>
            {kioskStream ? (
              <VideoElement subscriber={kioskStream} />
            ) : (
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: '100%',
                height: '100%',
                color: '#888',
                fontSize: '16px'
              }}>
                📹 KIOSK 카메라 연결 중...
              </div>
            )}
          </div>
        </div>

        {/* 오른쪽: 제품 선택 + 장바구니 영역 */}
        <div className={styles.cartWrapper}>
          {/* 제품 선택 영역 */}
          <div className={styles.productSection}>
            <div className={styles.productHeader}>제품 선택</div>
            <div className={styles.productGrid}>
              {PRODUCTS.map((product) => (
                <button
                  key={product.id}
                  className={styles.productButton}
                  onClick={() => handleProductClick(product)}
                >
                  {product.name}
                </button>
              ))}
            </div>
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
        {/* CallButton 숨김 처리 - 기능 삭제 아님 */}
        {/* <CallButton /> */}
        <div className={styles.scanningMessage}>
          <span className={styles.scanningDot}></span>
          상품 인식 중...
        </div>
        <button className={styles.paymentButton} onClick={handlePayment}>
          결제하기
        </button>
      </div>

      {/* 불일치 모달 */}
      <MismatchModal
        isOpen={showMismatchModal}
        onClose={() => setShowMismatchModal(false)}
        onProceedPayment={handleProceedPayment}
        mismatchedProduct={mismatchedProduct}
      />

      <BackConfirmModal
        isOpen={showBackModal}
        onClose={() => setShowBackModal(false)}
        onConfirm={handleBackConfirm}
      />

    </div>
  );
}
