# 경로를 받아서 사람 객체 검출, 영상을 저장하는 모듈
"""
from fastapi import FastAPI, UploadFile, File
import shutil
import os
import sys

# [중요] src 모듈을 찾기 위해 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data.video_processor import VideoPersonCropper # <--- 여기서 재사용!

app = FastAPI()

# 1. 서버 시작 시 모델을 미리 로딩 (Heavy Lifting)
# 이렇게 하면 요청이 올 때마다 모델을 다시 읽지 않아도 돼서 빠릅니다.
processor = VideoPersonCropper(model_path="yolov8n.pt")

@app.post("/predict/video")
async def predict_video(file: UploadFile = File(...)):
    # 2. 업로드된 파일을 임시 저장
    temp_input = f"temp_{file.filename}"
    temp_output = f"result_{file.filename}"
    
    with open(temp_input, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # 3. [핵심] 만들어둔 로직 재사용
    # 스크립트에서 쓰던 그 함수 그대로 사용!
    is_success = processor.process_video(temp_input, temp_output)
    
    if is_success:
        return {"status": "success", "message": "사람 검출 및 크롭 완료"}
    else:
        return {"status": "fail", "message": "사람이 검출되지 않았습니다."}
        
    # (실제론 처리가 끝나면 temp 파일 삭제 로직 등이 추가됨)
"""



import cv2
import os
import numpy as np
from ultralytics import YOLO

class VideoPersonCropper:
    def __init__(self, model_path='yolov8n.pt', target_size=(256, 256), confidence=0.5, padding=30):
        """
        사람 객체만 잘라내어 저장하는 전처리 클래스
        :param model_path: YOLO 모델 경로
        :param target_size: 저장될 영상 크기 (width, height)
        :param confidence: 객체 인식 임계값
        :param padding: 크롭 박스 여유 공간
        """
        print(f"🚀 YOLO 모델 로딩 중... ({model_path})")
        self.model = YOLO(model_path)
        self.target_size = target_size
        self.conf = confidence
        self.padding = padding

    def process_video(self, input_path, output_path):
        """
        단일 영상을 처리하여 저장
        :return: 성공 여부 (True/False)
        """
        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            print(f"❌ 영상을 열 수 없음: {input_path}")
            return False

        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0: fps = 30.0
        
        # 저장 폴더가 없으면 생성 (안전장치)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # 코덱 설정 (mp4v 권장)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = None
        saved_frame_count = 0

        while True:
            ret, frame = cap.read()
            if not ret: break

            # 1. YOLO 추론
            results = self.model.predict(frame, classes=0, conf=self.conf, verbose=False)

            # 2. 사람 감지 확인
            if len(results[0].boxes) > 0:
                # 가장 신뢰도 높은 사람 1명만 선택
                box = results[0].boxes[0].xyxy.cpu().numpy()[0]
                x1, y1, x2, y2 = map(int, box)

                # Padding 적용
                h, w, _ = frame.shape
                x1 = max(0, x1 - self.padding)
                y1 = max(0, y1 - self.padding)
                x2 = min(w, x2 + self.padding)
                y2 = min(h, y2 + self.padding)

                # Crop & Resize
                cropped_frame = frame[y1:y2, x1:x2]
                if cropped_frame.size > 0:
                    final_frame = cv2.resize(cropped_frame, self.target_size)

                    if writer is None:
                        writer = cv2.VideoWriter(output_path, fourcc, fps, self.target_size)
                    
                    writer.write(final_frame)
                    saved_frame_count += 1

        cap.release()
        if writer:
            writer.release()
        
        # 유효한 프레임이 없으면 빈 파일 삭제
        if saved_frame_count == 0:
            if os.path.exists(output_path):
                os.remove(output_path)
            return False

        return True