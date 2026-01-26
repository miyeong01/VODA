import torch
import numpy as np
import cv2
import mmcv

# MMAction2 관련 임포트
from mmaction.apis import init_recognizer
from mmaction.datasets.pipelines import Compose

# YOLO 관련 임포트 (Ultralytics 가정)
from ultralytics import YOLO

class TheftDetectionService:
    def __init__(self, yolo_path, tsm_config, tsm_checkpoint, device='cuda:0'):
        """
        yolo_path: YOLO 모델 가중치 경로 (예: 'yolov8n.pt')
        tsm_config: TSM 모델 설정 파일 경로 (.py)
        tsm_checkpoint: TSM 모델 가중치 파일 경로 (.pth)
        """
        print(f"🔄 [AI Service] 모델 로딩 시작... (Device: {device})")
        
        # 1. YOLO 모델 로드
        self.yolo_model = YOLO(yolo_path)
        
        # 2. TSM (MMAction2) 모델 로드
        self.tsm_model = init_recognizer(tsm_config, tsm_checkpoint, device=device)
        self.device = device

        # 3. TSM 전처리 파이프라인 재구성 (핵심 Bridge!)
        # 파일 읽기(LoadImage) 단계를 제거하고, 메모리상의 이미지를 처리하도록 구성
        cfg = self.tsm_model.cfg
        
        # 사용하시는 config 파일의 'img_norm_cfg' 값을 가져옵니다.
        # 만약 config에 없다면 직접 mean/std 값을 지정해야 합니다.
        if hasattr(cfg, 'img_norm_cfg'):
            norm_cfg = cfg.img_norm_cfg
        else:
            # 일반적인 ImageNet Mean/Std (Fallback)
            norm_cfg = dict(
                mean=[123.675, 116.28, 103.53], 
                std=[58.395, 57.12, 57.375], 
                to_rgb=True
            )

        # 메모리 입력용 파이프라인 조립
        pipeline_cfg = [
            dict(type='Normalize', **norm_cfg),
            dict(type='FormatShape', input_format='NCHW'),
            dict(type='Collect', keys=['imgs'], meta_keys=[]),
            dict(type='ToTensor', keys=['imgs'])
        ]
        self.pipeline = Compose(pipeline_cfg)
        print("✅ [AI Service] 모델 및 파이프라인 준비 완료")

    def detect_person(self, frame):
        """
        [매 프레임 호출] YOLO로 사람을 찾아 BBox 반환
        Return: [x1, y1, x2, y2] (Numpy array) or None
        """
        # 클래스 0 (Person)만 탐지
        results = self.yolo_model(frame, classes=[0], verbose=False, conf=0.5)
        
        if not results or len(results[0].boxes) == 0:
            return None
        
        # 여러 명일 경우 가장 신뢰도 높은(Confidence) 1명만 선택
        # (향후 Multi-person 추적을 원하면 트래킹 ID 로직 추가 필요)
        best_box = results[0].boxes.data[0].cpu().numpy()[:4].astype(int)
        return best_box

    def predict_with_crop(self, frame_buffer, bbox_buffer):
        """
        [4프레임마다 호출] 8개 프레임을 사람 중심으로 Crop하여 TSM 추론
        frame_buffer: List[np.ndarray] (길이 8)
        bbox_buffer: List[np.ndarray] (길이 8, None 포함 가능)
        """
        if len(frame_buffer) != 8:
            print("⚠️ 버퍼 크기 오류")
            return {'status': 'fail', 'label': 'Error'}

        cropped_imgs = []
        last_valid_bbox = None

        # 1. Crop 및 Resize (224x224)
        for i, frame in enumerate(frame_buffer):
            bbox = bbox_buffer[i]
            
            # 놓친 프레임은 직전 bbox 사용 (간단한 보간)
            if bbox is not None:
                last_valid_bbox = bbox
            elif last_valid_bbox is not None:
                bbox = last_valid_bbox
            else:
                # 처음부터 감지 안됐으면 전체 화면 사용
                h, w = frame.shape[:2]
                bbox = [0, 0, w, h]

            x1, y1, x2, y2 = bbox
            
            # 좌표가 이미지 벗어나지 않게 클램핑
            h, w = frame.shape[:2]
            x1 = max(0, x1); y1 = max(0, y1)
            x2 = min(w, x2); y2 = min(h, y2)

            # Crop 수행
            crop = frame[y1:y2, x1:x2]
            
            # 혹시 크기가 0이면 원본 사용
            if crop.size == 0: crop = frame

            # MMAction2는 RGB 선호
            crop_rgb = mmcv.bgr2rgb(crop)
            # TSM 입력 크기로 리사이즈
            crop_resized = cv2.resize(crop_rgb, (224, 224))
            
            cropped_imgs.append(crop_resized)

        # 2. 파이프라인 입력 데이터 구성
        data = dict(
            imgs=cropped_imgs, 
            img_shape=(224, 224), 
            modality='RGB',
            label=-1
        )

        # 3. 전처리 (Normalize -> ToTensor)
        try:
            data = self.pipeline(data)
        except Exception as e:
            print(f"❌ 전처리 파이프라인 에러: {e}")
            return {'status': 'error', 'label': 'Error'}

        # 4. 차원 확장 [1, 3, 8, 224, 224] 및 GPU 이동
        imgs_tensor = data['imgs'].unsqueeze(0).to(self.device)

        # 5. 추론 (Inference)
        with torch.no_grad():
            scores = self.tsm_model(return_loss=False, imgs=imgs_tensor)[0]
            # Softmax로 확률 변환
            probs = torch.nn.functional.softmax(torch.tensor(scores), dim=0).numpy()

        # 6. 결과 해석
        # (중요) 사용자의 클래스 순서에 맞춰야 합니다.
        # 예시: 0=Normal, 1=Theft 라고 가정
        pred_idx = np.argmax(probs)
        conf = probs[pred_idx]
        
        # 임계값 (0.8 이상일 때만 절도로 인정하는 등 튜닝 가능)
        # 여기서는 단순히 라벨만 반환
        label_map = {0: 'Normal', 1: 'Theft'} 
        result_label = label_map.get(pred_idx, 'Unknown')

        return {
            'status': 'success',
            'label': result_label,
            'confidence': float(conf),
            'raw_scores': probs
        }