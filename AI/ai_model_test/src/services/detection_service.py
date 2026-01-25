import os
import shutil
# 우리가 만든 모듈들 import
from src.data.video_processor import VideoPersonCropper
from src.models.action_predictor import ActionPredictor

class TheftDetectionService:
    def __init__(self, yolo_path, tsm_config_path, tsm_checkpoint_path):
        print("🔧 [Service] 절도 감지 서비스 초기화 중...")
        
        # 1. 전처리기 초기화 (YOLO)
        self.preprocessor = VideoPersonCropper(model_path=yolo_path)
        
        # 2. 판별기 초기화 (TSM)
        self.predictor = ActionPredictor(tsm_config_path, tsm_checkpoint_path)

    def analyze_video(self, original_video_path, temp_dir="./temp_inference"):
        """
        [영상 입력 -> 사람 크롭(전처리) -> 행동 인식(추론) -> 결과 반환]
        """
        os.makedirs(temp_dir, exist_ok=True)
        filename = os.path.basename(original_video_path)
        
        # 임시 크롭 파일 경로
        cropped_video_path = os.path.join(temp_dir, f"crop_{filename}")

        try:
            # Step 1: 전처리 (사람 감지 및 크롭)
            print(f"🔄 [Step 1] 전처리(YOLO) 수행 중: {filename}")
            is_person_detected = self.preprocessor.process_video(original_video_path, cropped_video_path)

            if not is_person_detected:
                return {
                    "status": "fail",
                    "message": "사람이 감지되지 않았습니다.",
                    "data": None
                }

            # Step 2: 행동 인식 (TSM 모델 추론)
            print(f"🧠 [Step 2] 행동 분석(TSM) 수행 중...")
            result = self.predictor.predict(cropped_video_path)

            # 결과 반환
            return {
                "status": "success",
                "message": "분석 완료",
                "data": {
                    "final_label": result['label'],
                    "confidence": result['confidence'],
                    "details": result['all_scores']
                }
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}
        
        finally:
            # (선택 사항) 분석 끝난 임시 크롭 파일 삭제
            # if os.path.exists(cropped_video_path):
            #     os.remove(cropped_video_path)
            pass