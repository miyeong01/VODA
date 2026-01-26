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
from ultralytics import YOLO

class VideoPersonCropper:
    def __init__(self, model_path='yolov8n.pt', target_size=(256, 256), confidence=0.5, padding=30):
        self.model = YOLO(model_path)
        self.target_size = target_size
        self.conf = confidence 
        self.padding = padding

    def process_video(self, input_path, output_path=None):
        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened(): return False, []

        fps = cap.get(cv2.CAP_PROP_FPS)
        writer = None
        processed_frames = [] 

        # 저장 경로가 있을 때만 Writer 준비
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            # writer 생성은 실제 프레임 크기를 알 수 있는 루프 안에서 하는 게 안전함

        while True:
            ret, frame = cap.read()
            if not ret: break

            # 1. YOLO 추론
            results = self.model.predict(frame, classes=0, conf=self.conf, verbose=False)

            # 2. 사람 감지 확인
            if len(results[0].boxes) > 0:
                box = results[0].boxes[0].xyxy.cpu().numpy()[0]
                x1, y1, x2, y2 = map(int, box)

                h, w, _ = frame.shape
                x1 = max(0, x1 - self.padding)
                y1 = max(0, y1 - self.padding)
                x2 = min(w, x2 + self.padding)
                y2 = min(h, y2 + self.padding)

                cropped_frame = frame[y1:y2, x1:x2]
                
                # 크롭된 이미지가 유효할 때만 처리
                if cropped_frame.size > 0:
                    final_frame = cv2.resize(cropped_frame, self.target_size)
                    
                    # 메모리에 담기 (나중에 쓸 수도 있음)
                    processed_frames.append(final_frame)

                    # [디스크 저장 로직]
                    if output_path:
                        if writer is None:
                            writer = cv2.VideoWriter(output_path, fourcc, fps, self.target_size)
                        writer.write(final_frame)

        cap.release()
        if writer: writer.release()
        
        # 파일은 생성됐지만 내용이 없는 경우 삭제 (YOLO가 사람을 못 잡았을 때)
        if output_path and len(processed_frames) == 0 and os.path.exists(output_path):
            os.remove(output_path)

        return len(processed_frames) > 0, processed_frames