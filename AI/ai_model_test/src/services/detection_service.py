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
        
        # 1. 겹치지 않는 임시 파일명 생성 (예: a1b2-c3d4.mp4)
        unique_filename = f"{uuid.uuid4()}.mp4"
        temp_crop_path = os.path.join(temp_dir, unique_filename)

        try:
            # -------------------------------------------------
            # Step 1: 전처리 (임시 파일로 저장)
            # -------------------------------------------------
            # [중요] None이 아니라 temp_crop_path를 넘겨줍니다.
            success, _ = self.preprocessor.process_video(input_path, output_path=temp_crop_path)

            if not success:
                return {"status": "fail", "message": "No person detected"}

            # -------------------------------------------------
            # Step 2: 추론 (저장된 임시 파일 읽기)
            # -------------------------------------------------
            # 파일이 실제로 존재하므로 에러가 나지 않습니다.
            result = self.predictor.predict(temp_crop_path)
            
            return {
                "status": "success",
                "data": result
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}

        finally:
            # -------------------------------------------------
            # Step 3: 뒷정리 (무조건 삭제)
            # -------------------------------------------------
            # 추론이 끝났으니 파일을 지워서 용량을 확보합니다.
            if os.path.exists(temp_crop_path):
                try:
                    os.remove(temp_crop_path)
                    print(f"🧹 임시 파일 삭제 완료: {temp_crop_path}")
                except Exception as e:
                    print(f"⚠️ 파일 삭제 실패: {e}")