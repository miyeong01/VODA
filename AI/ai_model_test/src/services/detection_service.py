import os
import uuid  # 고유한 파일명 생성을 위해 필요
from src.data.video_processor import VideoPersonCropper
from src.models.action_predictor import ActionPredictor

class TheftDetectionService:
    def __init__(self, yolo_path, tsm_config, tsm_checkpoint):
        self.preprocessor = VideoPersonCropper(model_path=yolo_path)
        self.predictor = ActionPredictor(tsm_config, tsm_checkpoint)

    def analyze_video(self, input_path, temp_dir="./temp_inference"):
        os.makedirs(temp_dir, exist_ok=True)
        
        # 1. 파일명 충돌 방지를 위해 UUID 사용
        unique_filename = f"{uuid.uuid4()}.mp4"
        cropped_path = os.path.join(temp_dir, unique_filename)

        try:
            # -------------------------------------------------
            # Step 1: 전처리 (파일로 잠시 저장)
            # -------------------------------------------------
            # output_path를 전달했으므로 디스크에 저장됨
            success, _ = self.preprocessor.process_video(input_path, output_path=cropped_path)

            if not success:
                return {"status": "fail", "message": "No person detected"}

            # -------------------------------------------------
            # Step 2: 추론 (저장된 임시 파일 읽기)
            # -------------------------------------------------
            result = self.predictor.predict(cropped_path)
            
            return {
                "status": "success",
                "result": result
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}

        finally:
            # -------------------------------------------------
            # Step 3: [중요] 뒷정리 (Clean-up)
            # 성공하든 실패하든(finally) 무조건 실행되어 파일 삭제
            # -------------------------------------------------
            if os.path.exists(cropped_path):
                os.remove(cropped_path)
                print(f"🧹 임시 파일 삭제 완료: {cropped_path}")