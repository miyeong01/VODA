"""
상품 인식 AI 서비스

YOLO 모델을 사용하여 키오스크 카메라에서 촬영된 상품을 탐지하고 카운팅합니다.
기존 TheftDetectionService 패턴을 따라 구현되었습니다.
"""
import os
import logging
import json
import numpy as np
from typing import List, Dict, Optional
from ultralytics import YOLO

logger = logging.getLogger(__name__)

# 전역 서비스 인스턴스 (싱글톤 패턴)
GLOBAL_PRODUCT_SERVICE: Optional['ProductDetectionService'] = None


class ProductDetectionService:
    """
    상품 인식 AI 서비스
    
    Features:
    - YOLO 기반 상품 객체 탐지
    - 클래스 ID → 상품명 자동 매핑
    - 상품별 개수 카운팅
    """
    
    def __init__(self, model_path: str, class_info_yaml: str = None, confidence_threshold: float = 0.5, device: str = None):
        """
        Args:
            model_path: 파인튜닝된 YOLO 모델 경로 (.pt 파일)
            class_info_yaml: 클래스 매핑 YAML 파일 경로 (선택 사항)
            confidence_threshold: 탐지 신뢰도 임계값 (기본값: 0.5)
            device: 디바이스 설정 (None이면 자동 감지, 'cuda:0' 또는 'cpu')
        """
        # Auto-detect device if not specified
        import torch
        if device is None:
            device = 'cuda:0' if torch.cuda.is_available() else 'cpu'
        
        logger.info(f"🔧 [Product Detection] 초기화... (Device: {device})")
        
        try:
            # YOLO 모델 로드
            self.model = YOLO(model_path)
            self.device = device
            self.confidence_threshold = confidence_threshold
            
            # 클래스 정보 로드
            if class_info_yaml and os.path.exists(class_info_yaml):
                # YAML 파일에서 클래스 정보 로드
                logger.info(f"📄 [Product Detection] YAML 파일에서 클래스 정보 로드: {class_info_yaml}")
                import yaml
                with open(class_info_yaml, 'r', encoding='utf-8') as f:
                    class_data = yaml.safe_load(f)
                
                # id_to_class 매핑 추출
                if 'id_to_class' in class_data:
                    # YAML에 정수 키가 있는 경우 (0: bbabbaro, 1: honeybutter, ...)
                    self.class_names = {int(k): v for k, v in class_data['id_to_class'].items()}
                elif 'classes' in class_data:
                    # 리스트 형태인 경우 (index를 키로 사용)
                    self.class_names = {i: name for i, name in enumerate(class_data['classes'])}
                else:
                    logger.warning("⚠️ [Product Detection] YAML 파일 형식 오류, 모델에서 클래스 정보 추출")
                    self.class_names = self.model.names
                
                # 한글 매핑 로드 (DB와 일치)
                if 'id_to_korean' in class_data:
                    self.korean_names = {int(k): v for k, v in class_data['id_to_korean'].items()}
                    logger.info(f"✅ [Product Detection] 한글 매핑 로드 완료: {self.korean_names}")
                else:
                    self.korean_names = None  # 한글 매핑 없으면 영문 사용
                
                logger.info(f"✅ [Product Detection] YAML에서 클래스 로드 완료: {self.class_names}")
            else:
                # 모델에서 클래스 이름 자동 추출
                if class_info_yaml:
                    logger.warning(f"⚠️ [Product Detection] YAML 파일을 찾을 수 없음: {class_info_yaml}")
                logger.info("📦 [Product Detection] 모델에서 클래스 정보 자동 추출")
                self.class_names = self.model.names  # {0: '새우깡', 1: '포카칩', ...}
                self.korean_names = None
            
            logger.info(f"✅ [Product Detection] 모델 로드 완료")
            if self.korean_names:
                logger.info(f"📦 [Product Detection] 인식 가능 상품 (한글): {list(self.korean_names.values())}")
            else:
                logger.info(f"📦 [Product Detection] 인식 가능 상품: {list(self.class_names.values())}")
            
        except FileNotFoundError:
            logger.error(f"❌ [Product Detection] 모델 파일을 찾을 수 없습니다: {model_path}")
            raise
        except Exception as e:
            logger.error(f"❌ [Product Detection] 모델 로드 실패: {e}")
            raise RuntimeError(f"상품 인식 모델 로드 실패: {e}")
    
    
    def detect_products(self, frame: np.ndarray) -> List[Dict[str, any]]:
        """
        프레임에서 상품을 탐지하고 카운팅
        
        Args:
            frame: RGB 이미지 배열 (OpenCV BGR 또는 RGB 모두 가능)
        
        Returns:
            [{"name": "새우깡", "count": 2}, {"name": "포카칩", "count": 1}, ...]
        """
        try:
            # YOLO 추론 실행
            results = self.model(
                frame, 
                verbose=False,  # 콘솔 출력 최소화
                conf=self.confidence_threshold,
                device=self.device
            )
            
            # 탐지된 객체가 없는 경우
            if not results or len(results) == 0 or len(results[0].boxes) == 0:
                logger.info("[Product Detection] 탐지된 상품 없음")
                return []
            
            # 상품별 카운팅
            product_counts = {}
            
            for box in results[0].boxes:
                class_id = int(box.cls[0])  # 클래스 ID
                confidence = float(box.conf[0])  # 신뢰도
                
                # 클래스 ID → 상품명 매핑
                product_name = self._map_class_to_product(class_id)
                
                # 카운팅
                if product_name in product_counts:
                    product_counts[product_name] += 1
                else:
                    product_counts[product_name] = 1
                
                logger.debug(f"  - {product_name} (신뢰도: {confidence:.2f})")
            
            # 결과 리스트 생성
            detected_items = [
                {"name": name, "count": count}
                for name, count in product_counts.items()
            ]
            
            logger.info(f"✅ [Product Detection] {len(detected_items)}종 상품 탐지 완료")
            
            return detected_items
            
        except Exception as e:
            logger.error(f"❌ [Product Detection] 추론 실패: {e}", exc_info=True)
            # 에러 발생 시 빈 리스트 반환 (시스템 안정성 보장)
            return []
    
    
    def _map_class_to_product(self, class_id):
        """
        클래스 ID를 상품명으로 매핑
        
        Args:
            class_id: YOLO 모델이 반환한 클래스 ID
        
        Returns:
            상품명 (한글 매핑이 있으면 한글, 없으면 영문)
        """
        # 한글 매핑 우선 사용
        if self.korean_names and class_id in self.korean_names:
            return self.korean_names[class_id]
        # 한글 매핑 없으면 영문 사용
        elif class_id in self.class_names:
            return self.class_names[class_id]
        else:
            logger.warning(f"⚠️ [Product Detection] 알 수 없는 클래스 ID: {class_id}")
            return f"Unknown_{class_id}"


# =============================================================================
# 서비스 초기화 함수 (main.py에서 호출)
# =============================================================================

def initialize_product_detection_model():
    """
    서버 시작 시 호출하여 상품 인식 모델 로드
    
    환경 변수 또는 config에서 모델 경로를 가져옵니다.
    """
    global GLOBAL_PRODUCT_SERVICE
    
    try:
        from app.core.config import get_settings
        settings = get_settings()
        
        # 모델 경로 확인
        model_path = settings.PRODUCT_DETECTION_MODEL_PATH
        class_info_yaml = settings.PRODUCT_CLASS_INFO_YAML
        
        # 상대 경로를 절대 경로로 변환 (경로 정규화 포함)
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        if not os.path.isabs(model_path):
            # os.path.normpath()로 .. 경로를 올바르게 정규화
            model_path = os.path.normpath(os.path.join(base_dir, model_path))
        
        if class_info_yaml and not os.path.isabs(class_info_yaml):
            class_info_yaml = os.path.normpath(os.path.join(base_dir, class_info_yaml))
        
        # 모델 파일 존재 확인
        if not os.path.exists(model_path):
            logger.warning(f"⚠️ [Product Detection] 모델 파일이 없습니다: {model_path}")
            logger.warning(f"⚠️ [Product Detection] 상품 인식 기능이 비활성화됩니다. API는 빈 리스트를 반환합니다.")
            GLOBAL_PRODUCT_SERVICE = None
            return
        
        # 서비스 인스턴스 생성 (device는 자동 감지됨)
        GLOBAL_PRODUCT_SERVICE = ProductDetectionService(
            model_path=model_path,
            class_info_yaml=class_info_yaml,
            confidence_threshold=settings.PRODUCT_DETECTION_CONFIDENCE
            # device 파라미터 제거: __init__에서 자동 감지
        )
        
        logger.info("✅ [Product Detection] 서비스 초기화 완료")
        
    except Exception as e:
        logger.error(f"❌ [Product Detection] 서비스 초기화 실패: {e}")
        logger.warning(f"⚠️ [Product Detection] 상품 인식 기능이 비활성화됩니다.")
        GLOBAL_PRODUCT_SERVICE = None


def get_product_detection_service() -> Optional[ProductDetectionService]:
    """
    전역 상품 인식 서비스 인스턴스 반환
    
    Returns:
        ProductDetectionService 인스턴스 또는 None (모델 미로드 시)
    """
    return GLOBAL_PRODUCT_SERVICE
