import torch
import numpy as np
import cv2
import mmcv
import os, sys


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
    print(f"⚠️ Warning: torch.serialization.add_safe_globals not found (Current Torch: {torch.__version__})")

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
        print(f"✅ MMAction2 경로 추가됨: {MMACTION_ROOT}")

    from mmaction.apis import init_recognizer, inference_recognizer
    from mmaction.structures import ActionDataSample
    
    # 구버전: from mmaction.datasets.pipelines import Compose
    # 신버전(v1.x): mmcv에서 Compose를 가져옵니다.
    from mmcv.transforms import Compose
    
    # 호환성 모듈
    from mmengine.logging.history_buffer import HistoryBuffer 
    from mmengine.dataset import Compose as MMCompose # 혹시 몰라 추가
    
except ImportError as e:
    print(f"❌ 설정 실패: {e}")
    # 경로 디버깅용
    print(f"참조하려던 경로: {MMACTION_ROOT}")
    sys.exit(1)

# YOLO 관련 임포트 (Ultralytics 가정)
from ultralytics import YOLO


# =============================================================================
# 2. AI 서비스 클래스 (v1.x 최적화)
# =============================================================================
class TheftDetectionService:
    def __init__(self, yolo_path, tsm_config, tsm_checkpoint, device='cuda:0'):
        print(f"🔄 [AI Service] 초기화... (Device: {device})")
        
        # 1. YOLO 로드
        self.yolo_model = YOLO(yolo_path)
        
        # 2. TSM 로드 (v1.x 설정 파일이므로 init_recognizer가 바로 작동합니다)
        try:
            self.tsm_model = init_recognizer(tsm_config, tsm_checkpoint, device=device)
            self.device = device
            self.tsm_model.eval()
        except Exception as e:
            raise RuntimeError(f"❌ TSM 모델 로드 실패: {e}\n💡Config 파일 경로가 정확한지 확인하세요.")

        print("✅ [AI Service] 준비 완료 (v1.x Mode)")  # 서버 배포 시 삭제?

    def detect_person(self, frame):
        """YOLO 사람 감지"""
        results = self.yolo_model(frame, classes=[0], verbose=False, conf=0.5)
        if not results or len(results[0].boxes) == 0:
            return None
        return results[0].boxes.data[0].cpu().numpy()[:4].astype(int)

    def predict_with_crop(self, frame_buffer, bbox_buffer):
        """Crop 후 TSM 추론 (v1.x 파이프라인 적용)"""
        if len(frame_buffer) != 8:
            return {'label': 'Error', 'confidence': 0.0}

        cropped_imgs = []
        last_valid_bbox = None

        # --- 1. 전처리 (Crop & Resize) ---
        for i, frame in enumerate(frame_buffer):
            bbox = bbox_buffer[i]
            
            # BBox 보간 (놓친 프레임 채우기)
            if bbox is not None:
                last_valid_bbox = bbox
            elif last_valid_bbox is not None:
                bbox = last_valid_bbox
            else:
                h, w = frame.shape[:2]
                bbox = [0, 0, w, h]

            x1, y1, x2, y2 = bbox
            h, w = frame.shape[:2]
            x1, x2 = np.clip([x1, x2], 0, w)
            y1, y2 = np.clip([y1, y2], 0, h)

            # Crop
            if x2 > x1 and y2 > y1:
                crop = frame[y1:y2, x1:x2]
            else:
                crop = frame

            # [중요] OpenCV(BGR) -> RGB 변환
            # crop = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
            crop_resized = cv2.resize(crop, (224, 224))     # Resize (224x224)
            cropped_imgs.append(crop_resized)

        # --- 2. 텐서 변환 및 수동 정규화 (이게 빠져서 문제가 된 것입니다!) ---
        try:
            # (1) Numpy 변환 [Time, Height, Width, Channel]
            imgs_np = np.array(cropped_imgs, dtype=np.float32)

            # (2) [핵심] 정규화 (Normalization)
            # 입력값을 0~255에서 -2~2 범위로 압축합니다.
            mean = np.array([123.675, 116.28, 103.53], dtype=np.float32)
            std = np.array([58.395, 57.12, 57.375], dtype=np.float32)
            imgs_np = (imgs_np - mean) / std

            # 0:Time(8), 3:Channel(3), 1:Height(224), 2:Width(224)  (Time, Channel, Height, Width)
            imgs_np = imgs_np.transpose(0, 3, 1, 2)

            # (4) 텐서 변환 및 배치 추가
            imgs_tensor = torch.from_numpy(imgs_np).float().unsqueeze(0).to(self.device)

        except Exception as e:
            print(f"❌ 전처리 에러: {e}")
            return {'status': 'error', 'label': 'Error'}
        
        # 3. 메타데이터 생성 (v1.x 필수)
        # 모델이 추론 시 이미지 크기 정보를 필요로 하므로 더미 데이터를 만들어줍니다.
        data_sample = ActionDataSample()
        data_sample.set_metainfo(dict(img_shape=(224, 224)))
        data_samples = [data_sample]

        # 4. 추론 (Inference)
        try:
            with torch.no_grad():
                # MMAction2 v1.x 호출 규격: (inputs, data_samples, mode='predict')
                result = self.tsm_model(imgs_tensor, data_samples, mode='predict')

            # 결과 추출
            scores = result[0].pred_score
            probs = scores.cpu().numpy()
            
            # --- 결과 포맷팅 ---
            # 학습할 때 사용한 클래스 순서와 일치해야 합니다. (예: 0:Normal, 1:Theft)
            classes = ['Normal', 'Theft']
            pred_idx = np.argmax(probs)
            
            return {
                'status': 'success',
                'label': classes[pred_idx],
                'confidence': float(probs[pred_idx]),
                'scores': probs.tolist()
            }

        except Exception as e:
            print(f"❌ 추론 에러: {e}")
            import traceback
            traceback.print_exc()
            return {'status': 'error', 'label': 'Error'}