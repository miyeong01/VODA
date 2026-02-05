import torch
import numpy as np
import cv2
import logging
import mmcv
import os, sys

logger = logging.getLogger(__name__)


# PyTorch 2.6+의 보안 검사(weights_only)를 우회하여 체크포인트를 로드
_original_torch_load = torch.load
def patched_torch_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(*args, **kwargs)
torch.load = patched_torch_load

# Safe Globals 설정 (HistoryBuffer 등 허용)
from mmengine.logging.history_buffer import HistoryBuffer
try:
    from numpy.core.multiarray import _reconstruct
except:
    try: from numpy._core.multiarray import _reconstruct
    except: _reconstruct = None



safe_list = [HistoryBuffer, np.ndarray, np.dtype]
if _reconstruct: safe_list.append(_reconstruct)

# [수정] PyTorch 버전 호환성 처리 (2.1.0에는 add_safe_globals가 없음)
if hasattr(torch.serialization, 'add_safe_globals'):
    torch.serialization.add_safe_globals(safe_list)
else:
    logger.warning(f"⚠️ Warning: torch.serialization.add_safe_globals not found (Current Torch: {torch.__version__})")

# -----------------------------------------------------------------------------
# 1. 경로 설정
# -----------------------------------------------------------------------------
try:
    CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
    
    # [수정] Docker 환경 변수 지원 (PROJECT_ROOT가 설정되어 있으면 사용)
    env_root = os.getenv("PROJECT_ROOT")
    if env_root:
        PROJECT_ROOT = env_root
    else:
        # 로컬 환경: 4단계 상위 (services -> app -> fastapi -> ai_fe_fastapi -> AI)
        PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(CURRENT_DIR))))

    # MMAction2 경로 지정
    MMACTION_ROOT = os.path.join(PROJECT_ROOT, 'ai_model_test', 'src', 'external', 'mmaction2')
    
    if MMACTION_ROOT not in sys.path:
        sys.path.append(MMACTION_ROOT)
        logger.info(f"✅ MMAction2 경로 추가됨: {MMACTION_ROOT}")

    from mmaction.apis import init_recognizer, inference_recognizer
    from mmaction.structures import ActionDataSample
    
    # 구버전: from mmaction.datasets.pipelines import Compose
    # 신버전(v1.x): mmcv에서 Compose를 가져옵니다.
    from mmcv.transforms import Compose
    
    # 호환성 모듈
    from mmengine.logging.history_buffer import HistoryBuffer 
    from mmengine.dataset import Compose as MMCompose # 혹시 몰라 추가
    
except ImportError as e:
    logger.error(f"❌ 설정 실패: {e}")
    # 경로 디버깅용
    logger.error(f"참조하려던 경로: {MMACTION_ROOT}")
    sys.exit(1)

# YOLO 관련 임포트 (Ultralytics 가정)
from ultralytics import YOLO


# =============================================================================
# 2. AI 서비스 클래스 (v1.x 최적화)
# =============================================================================
class TheftDetectionService:
    def __init__(self, yolo_path, tsm_config, tsm_checkpoint, device=None):
        # Auto-detect device if not specified
        if device is None:
            device = 'cuda:0' if torch.cuda.is_available() else 'cpu'
        
        logger.info(f"🔧 [AI Service] 초기화... (Device: {device})")
        
        # 1. YOLO 로드
        self.yolo_model = YOLO(yolo_path)
        
        # 2. TSM 로드 (v1.x 설정 파일이므로 init_recognizer가 바로 작동합니다)
        try:
            self.tsm_model = init_recognizer(tsm_config, tsm_checkpoint, device=device)
            self.device = device
            self.tsm_model.eval()
        except Exception as e:
            raise RuntimeError(f"❌ TSM 모델 로드 실패: {e}\n💡Config 파일 경로가 정확한지 확인하세요.")

        logger.info(f"✅ [AI Service] 준비 완료 (Device: {self.device})")

    def detect_person(self, frame):
        """YOLO 사람 감지"""
        results = self.yolo_model(frame, classes=[0], verbose=False, conf=0.5)
        if not results or len(results[0].boxes) == 0:
            return None
        return results[0].boxes.data[0].cpu().numpy()[:4].astype(int)

    def predict_pre_cropped(self, frame_buffer):
        """
        이미 Crop 및 Resize(224x224) 완료된 프레임들을 받아 추론
        (pipeline에서 전처리를 마친 상태)
        """
        if len(frame_buffer) != 8:
            return {'label': 'Error', 'confidence': 0.0}

        # tensor 변환 및 정규화
        try:
            # Numpy 변환
            imgs_np = np.array(frame_buffer, dtype=np.float32)

            # 정규화 (Normalization)
            mean = np.array([123.675, 116.28, 103.53], dtype=np.float32)
            std = np.array([58.395, 57.12, 57.375], dtype=np.float32)
            imgs_np = (imgs_np - mean) / std

            # 차원 변경 [T, H, W, C] -> [T, C, H, W]
            imgs_np = imgs_np.transpose(0, 3, 1, 2)

            # GPU 텐서 변환
            imgs_tensor = torch.from_numpy(imgs_np).float().unsqueeze(0).to(self.device)

        except Exception as e:
            logger.error(f"❌ 전처리 에러: {e}")
            return {'status': 'error', 'label': 'Error'}
        
        # --- 메타데이터 및 추론 ---
        data_sample = ActionDataSample()
        data_sample.set_metainfo(dict(img_shape=(224, 224)))
        data_samples = [data_sample]

        try:
            with torch.no_grad():
                result = self.tsm_model(imgs_tensor, data_samples, mode='predict')

            scores = result[0].pred_score
            probs = scores.cpu().numpy()
            
            classes = ['Normal', 'Theft']
            pred_idx = np.argmax(probs)
            
            return {
                'status': 'success',
                'label': classes[pred_idx],
                'confidence': float(probs[pred_idx]),
                'scores': probs.tolist()
            }

        except Exception as e:
            logger.error(f"❌ 추론 에러: {e}")
            return {'status': 'error', 'label': 'Error'}