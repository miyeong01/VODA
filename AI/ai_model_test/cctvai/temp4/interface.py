import sys, os
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))

import torch
import torch.nn as nn
import cv2
import numpy as np
import argparse
from collections import deque
from ultralytics import YOLO
from ops.models import TSN  # 학습 코드와 동일하게 ops 폴더 필요

# ====================================================
# [1] 설정 (Configuration)
# ====================================================
# 학습된 모델 경로 (가장 성능 좋았던 것)
CHECKPOINT_PATH = r"C:\Users\SSAFY\Downloads\best_model.pth"

# 입력 소스: 0 (웹캠), 또는 "video.mp4" (파일 경로)
# VIDEO_SOURCE = 0 
VIDEO_SOURCE = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_03.이상행동_12.절도\C_3_12_1_BU_SMA_08-28_13-50-59_CC_RGB_DF2_M1.mp4"


# 모델 설정 (학습 때와 동일해야 함)
NUM_SEGMENTS = 8
NUM_CLASSES = 2
IMG_SIZE = 224

# 임계값 (확률이 이보다 낮으면 '판단 보류' 또는 '정상' 처리)
CONFIDENCE_THRESHOLD = 0.7

# ====================================================
# [2] 모델 로드 및 전처리 함수
# ====================================================
def load_model(checkpoint_path, device):
    print("Loading TSM Model...")
    model = TSN(
        num_class=400,
        num_segments=NUM_SEGMENTS,
        modality='RGB',
        base_model='resnet50',
        consensus_type='avg',
        is_shift=True,
        shift_div=8,
        dropout=0.5,
        img_feature_dim=256,
        pretrain='imagenet'
    )
    
    # FC 레이어 교체
    in_features = model.new_fc.in_features
    model.new_fc = nn.Linear(in_features, NUM_CLASSES)
    
    # 가중치 로드
    if checkpoint_path:
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        try:
            model.load_state_dict(checkpoint)
            print("✅ Model loaded successfully!")
        except:
            # state_dict 키 불일치 시 처리
            state_dict = checkpoint['state_dict'] if 'state_dict' in checkpoint else checkpoint
            new_state_dict = {k.replace("module.", ""): v for k, v in state_dict.items()}
            model.load_state_dict(new_state_dict)
            print("✅ Model loaded (with key adjustment)!")
            
    model.to(device)
    model.eval()
    return model

def preprocess_frame(frame):
    """ 이미지를 모델 입력 형태(224x224, Normalized Tensor)로 변환 """
    # 1. Resize
    frame = cv2.resize(frame, (IMG_SIZE, IMG_SIZE))
    
    # 2. BGR -> RGB
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # 3. Normalize (ImageNet Mean/Std)
    frame = frame.astype(np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    frame = (frame - mean) / std
    
    # 4. To Tensor (H, W, C) -> (C, H, W)
    frame = frame.transpose(2, 0, 1)
    return torch.FloatTensor(frame)

# ====================================================
# [3] 메인 실행 루프
# ====================================================
def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # 1. 모델 준비 (YOLO + TSM)
    yolo_model = YOLO("yolov8n.pt")  # 사람 탐지용
    action_model = load_model(CHECKPOINT_PATH, device)

    # 2. 영상 소스 열기
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print(f"Cannot open video source: {VIDEO_SOURCE}")
        return

    # 3. 프레임 버퍼 (큐) 초기화
    # 16프레임을 저장해두고, 꽉 차면 모델에 넣음
    frame_buffer = deque(maxlen=NUM_SEGMENTS)
    
    # 화면 표시용 변수
    current_label = "Waiting..."
    current_prob = 0.0
    box_color = (255, 255, 255) # 흰색

    print("🚀 Real-time Inference Started. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret: break

        # --- [Step 1] YOLO로 사람 탐지 ---
        results = yolo_model(frame, verbose=False, classes=[0]) # 0: person
        
        person_box = None
        max_area = 0

        # 가장 크게 잡힌 사람 1명만 선택 (주 대상)
        if results[0].boxes:
            for box in results[0].boxes.xyxy.cpu().numpy():
                x1, y1, x2, y2 = map(int, box)
                area = (x2 - x1) * (y2 - y1)
                if area > max_area:
                    max_area = area
                    person_box = [x1, y1, x2, y2]

        # --- [Step 2] 사람 영역 Crop & Buffer 저장 ---
        if person_box:
            x1, y1, x2, y2 = person_box
            
            # 화면 밖으로 나가는 좌표 보정 (Clamping)
            h, w = frame.shape[:2]
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)

            # 유효한 박스라면 Crop
            if x2 > x1 and y2 > y1:
                cropped = frame[y1:y2, x1:x2]
                
                # 전처리 후 버퍼에 추가
                input_tensor = preprocess_frame(cropped)
                frame_buffer.append(input_tensor)
        else:
            # 사람이 없으면 버퍼 초기화할지, 유지할지 결정
            # 여기선 끊김 방지를 위해 아무것도 안 함 (또는 검은 화면 추가 가능)
            pass

        # --- [Step 3] 버퍼가 꽉 차면(16프레임) 추론 실행 ---
        if len(frame_buffer) == NUM_SEGMENTS:
            # Stack: (16, C, H, W) -> Permute: (C, 16, H, W) -> Batch: (1, C, 16, H, W)
            input_clip = torch.stack(list(frame_buffer))
            input_clip = input_clip.permute(1, 0, 2, 3).contiguous().unsqueeze(0).to(device)

            with torch.no_grad():
                outputs = action_model(input_clip)
                probs = torch.nn.functional.softmax(outputs, dim=1)
                pred_idx = torch.argmax(probs, dim=1).item()
                prob_val = probs[0][pred_idx].item()

                # 확률이 낮으면 판단 유보
                if prob_val > CONFIDENCE_THRESHOLD:
                    if pred_idx == 1:
                        current_label = "THEFT DETECTED!"
                        box_color = (0, 0, 255) # 빨강 (경고)
                        current_prob = prob_val
                    else:
                        current_label = "Normal"
                        box_color = (0, 255, 0) # 초록 (안전)
                        current_prob = prob_val
                else:
                    current_label = "Uncertain"
                    box_color = (0, 255, 255) # 노랑 (애매함)
            
            # 실시간성을 위해 큐를 완전히 비우지 않고,
            # 매 프레임마다 Sliding Window 방식으로 추론하려면 popleft() 하나만 수행 (자동)
            # 하지만 연산 부하를 줄이려면 여기서 몇 개 비워줄 수도 있음.

        # --- [Step 4] 결과 시각화 (UI 그리기) ---
        if person_box:
            x1, y1, x2, y2 = person_box
            cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
            
            # 텍스트 배경
            label_text = f"{current_label} ({current_prob*100:.1f}%)"
            (tw, th), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
            cv2.rectangle(frame, (x1, y1 - 30), (x1 + tw, y1), box_color, -1)
            
            # 텍스트 (검은색)
            cv2.putText(frame, label_text, (x1, y1 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

        # 전체 상태 표시줄
        cv2.putText(frame, f"Buffer: {len(frame_buffer)}/{NUM_SEGMENTS}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        cv2.imshow("Real-time Action Recognition", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()