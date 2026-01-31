"""
KIOSK 카메라 상품 인식 파이프라인

run_ai_pipeline과 유사한 구조로 설계되었습니다.
KIOSK 카메라에서 수신한 프레임을 상품 인식 모델로 분석합니다.
"""
import logging
import numpy as np
from app.services.session_manager import SessionAIState
from app.services.product_detection_service import get_product_detection_service

logger = logging.getLogger(__name__)


def run_product_pipeline(image: np.ndarray, state: SessionAIState) -> dict:
    """
    KIOSK 카메라 상품 인식 파이프라인
    
    WebSocket으로 수신한 프레임을 YOLO 기반 상품 인식 모델로 분석합니다.
    
    Args:
        image: OpenCV 이미지 (BGR 포맷)
        state: 세션 상태 (카메라별 상태 관리용)
    
    Returns:
        {
            "status": "ProductDetected" | "NoProduct" | "Error",
            "products": [{"name": "새우깡", "count": 2}, ...],
            "message": "에러 메시지 (에러 발생 시만)"
        }
    
    Examples:
        >>> image = cv2.imread("kiosk_frame.jpg")
        >>> result = run_product_pipeline(image, state)
        >>> print(result["products"])
        [{"name": "새우깡", "count": 2}, {"name": "포카칩", "count": 1}]
    """
    # 전역 상품 인식 서비스 가져오기
    product_service = get_product_detection_service()
    
    if product_service is None:
        logger.warning("[Product Pipeline] 상품 인식 모델이 로드되지 않았습니다")
        return {
            "status": "Error",
            "message": "Product detection model not loaded",
            "products": []
        }
    
    try:
        # 상품 인식 실행
        detected_products = product_service.detect_products(image)
        
        # 결과 반환
        if detected_products and len(detected_products) > 0:
            logger.info(f"[Product Pipeline] {len(detected_products)}종 상품 탐지 완료")
            for product in detected_products:
                logger.debug(f"  - {product['name']}: {product['count']}개")
            
            return {
                "status": "ProductDetected",
                "products": detected_products
            }
        else:
            logger.debug("[Product Pipeline] 탐지된 상품 없음")
            return {
                "status": "NoProduct",
                "products": []
            }
    
    except Exception as e:
        logger.error(f"[Product Pipeline] 상품 인식 실패: {e}", exc_info=True)
        return {
            "status": "Error",
            "message": str(e),
            "products": []
        }
