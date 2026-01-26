import os, sys
import torch
import mmengine
from mmengine.logging.history_buffer import HistoryBuffer 

# 1. 현재 파일(action_predictor.py)의 위치: .../src/models/
current_dir = os.path.dirname(os.path.abspath(__file__))

# 2. mmaction2가 있는 위치 계산: .../src/external/mmaction2
mmaction_root = os.path.abspath(os.path.join(current_dir, '../external/mmaction2'))

# 3. 파이썬 라이브러리 경로(sys.path)에 추가
if mmaction_root not in sys.path:
    sys.path.append(mmaction_root)

from mmaction.apis import init_recognizer, inference_recognizer


# 최신 PyTorch/MMAction2 호환성 이슈 해결
torch.serialization.add_safe_globals([HistoryBuffer])

class ActionPredictor:
    def __init__(self, config_path, checkpoint_path, device=None):
        """
        MMAction2 TSM 모델 초기화
        """
        self.device = device if device else ('cuda:0' if torch.cuda.is_available() else 'cpu')
        print(f"🚀 [Model] TSM 모델 로딩 중... ({self.device})")
        
        try:
            self.model = init_recognizer(config_path, checkpoint_path, device=self.device)
            # 클래스 라벨 정의 (학습시 설정한 순서대로)
            self.classes = ['Normal', 'Theft'] 
        except Exception as e:
            raise RuntimeError(f"❌ 모델 초기화 실패: {e}")

    def predict(self, video_path):
        """
        영상 경로를 받아 추론 결과(딕셔너리) 반환
        """
        # 1. MMAction2 추론
        result = inference_recognizer(self.model, video_path)
        
        # 2. 결과 파싱 (Tensor -> List)
        pred_scores = result.pred_score.tolist()
        
        # 3. 최고 점수 클래스 찾기
        max_score = max(pred_scores)
        max_index = pred_scores.index(max_score)
        result_label = self.classes[max_index]

        # 4. 깔끔한 딕셔너리로 반환 (서비스 레이어가 쓰기 편하게)
        return {
            "label": result_label,
            "confidence": max_score,
            "all_scores": dict(zip(self.classes, pred_scores))
        }