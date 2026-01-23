import sys, os
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))
import sys, os
import cv2
import torch
import torch.nn as nn
import numpy as np
from collections import deque
from ultralytics import YOLO  # 사람 감지용
from ops.models import TSN    # 모델 정의 (ops 폴더 필요)

# ====================================================
# [1] 설정 (Configuration)
# ====================================================
# 학습된 모델 가중치 경로
CHECKPOINT_PATH = r"C:\ssafy\git\vscode\cctvai\temp4\checkpoints_crop\best_model.pth" 
# 테스트할 동영상 경로 (0은 웹캠)
VIDEO_SOURCE = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_03.이상행동_12.절도\C_3_12_1_BU_SMC_08-07_13-30-11_CB_RGB_DF2_M1.mp4"


# --- [여기서 숫자를 조절하세요] ---
# 0.0 : 원본 크기 그대로
# 0.1 : 상하좌우 10%씩 확장
# 0.3 : 상하좌우 30%씩 확장 (추천)
# 0.5 : 상하좌우 50%씩 확장 (배경이 많이 포함됨)
BOX_PADDING_RATIO = 0.4
# -------------------------------

NUM_SEGMENTS = 16
NUM_CLASSES = 2
IMG_SIZE = 224
CONFIDENCE_THRESHOLD = 0.7
FRAME_INTERVAL = 1

# ====================================================
# [2] 모델 로드 및 전처리
# ====================================================
def load_tsm_model(checkpoint_path, device):
    print("Loading TSM Model...")
    model = TSN(num_class=400, num_segments=NUM_SEGMENTS, modality='RGB',
                base_model='resnet50', consensus_type='avg', is_shift=True,
                shift_div=8, dropout=0.5, img_feature_dim=256, pretrain='imagenet')
    model.new_fc = nn.Linear(model.new_fc.in_features, NUM_CLASSES)
    
    if os.path.exists(checkpoint_path):
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        state_dict = checkpoint['state_dict'] if 'state_dict' in checkpoint else checkpoint
        new_state_dict = {k.replace("module.", ""): v for k, v in state_dict.items()}
        model.load_state_dict(new_state_dict)
        print("✅ Model loaded successfully!")
    else:
        print(f"⚠️ Error: Checkpoint not found at {checkpoint_path}")
        sys.exit(1)
        
    model.to(device)
    model.eval()
    return model

def preprocess_frame(crop_img):
    crop_img = cv2.resize(crop_img, (IMG_SIZE, IMG_SIZE))
    crop_img = cv2.cvtColor(crop_img, cv2.COLOR_BGR2RGB)
    img = crop_img.astype(np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    img = (img - mean) / std
    img = img.transpose(2, 0, 1)
    return torch.FloatTensor(img)

def visualize_input_clip(input_tensor):
    try:
        if input_tensor.dim() == 5:
            frames = input_tensor.squeeze(0).permute(1, 2, 3, 0).cpu().numpy()
        else:
            frames = input_tensor.permute(1, 2, 3, 0).cpu().numpy()
            
        if frames.shape[0] == 0: return

        mean = np.array([0.485, 0.456, 0.406])
        std = np.array([0.229, 0.224, 0.225])
        
        grid_rows = []
        h, w = frames.shape[1], frames.shape[2]
        blank_image = np.zeros((h, w, 3), dtype=np.uint8)

        for i in range(0, 16, 4): 
            row_imgs = []
            for j in range(4):
                idx = i + j
                if idx < frames.shape[0]:
                    img = frames[idx]
                    img = (img * std) + mean
                    img = np.clip(img, 0, 1)
                    img = (img * 255).astype(np.uint8)
                    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
                    cv2.putText(img, f"{idx+1}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                    cv2.rectangle(img, (0,0), (w-1, h-1), (0, 255, 0), 2)
                    row_imgs.append(img)
                else:
                    row_imgs.append(blank_image)
            grid_rows.append(np.hstack(row_imgs))
        
        final_grid = np.vstack(grid_rows)
        final_grid = cv2.resize(final_grid, (600, 600))
        cv2.imshow("Debug: Input Clip", final_grid)
    except Exception as e:
        print(f"Visualization Error: {e}")

# ====================================================
# [NEW] 박스 확장 함수
# ====================================================
def expand_box(box, img_w, img_h, ratio):
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    
    # 확장할 크기 계산
    pad_w = int(w * ratio)
    pad_h = int(h * ratio)
    
    # 좌표 확장 및 이미지 벗어남 방지 (Clamping)
    nx1 = max(0, x1 - pad_w)
    ny1 = max(0, y1 - pad_h)
    nx2 = min(img_w, x2 + pad_w)
    ny2 = min(img_h, y2 + pad_h)
    
    return [nx1, ny1, nx2, ny2]

# ====================================================
# [3] 메인 실행 루프
# ====================================================
def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    yolo_model = YOLO("yolov8n.pt")
    action_model = load_tsm_model(CHECKPOINT_PATH, device)

    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print(f"Cannot open video: {VIDEO_SOURCE}")
        return

    frame_buffer = deque(maxlen=NUM_SEGMENTS)
    frame_cnt = 0
    current_state = "Normal"
    prob_text = "0.0%"
    box_color = (0, 255, 0)
    paused = False

    print("🚀 Inference Started...")
    print(f"🔧 Box Padding Ratio: {BOX_PADDING_RATIO}")

    while True:
        if not paused:
            ret, frame = cap.read()
            if not ret:
                print("Video Finished. Rewinding...")
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                frame_buffer.clear()
                frame_cnt = 0
                continue
            
            frame_cnt += 1

            # YOLO Detect
            results = yolo_model(frame, verbose=False, classes=[0])
            person_box = None
            max_area = 0

            if results[0].boxes:
                for box in results[0].boxes.xyxy.cpu().numpy():
                    x1, y1, x2, y2 = map(int, box)
                    area = (x2 - x1) * (y2 - y1)
                    if area > max_area:
                        max_area = area
                        person_box = [x1, y1, x2, y2]
            
            # 박스가 있고 처리 주기일 때
            final_box = None
            if person_box:
                h_img, w_img = frame.shape[:2]
                
                # [★ 중요] 박스 확장 함수 호출
                final_box = expand_box(person_box, w_img, h_img, BOX_PADDING_RATIO)
                
                if (frame_cnt % FRAME_INTERVAL == 0):
                    fx1, fy1, fx2, fy2 = final_box
                    if fx2 > fx1 and fy2 > fy1:
                        cropped = frame[fy1:fy2, fx1:fx2]
                        input_tensor = preprocess_frame(cropped)
                        frame_buffer.append(input_tensor)

            # 추론
            if len(frame_buffer) == NUM_SEGMENTS:
                input_clip = torch.stack(list(frame_buffer))
                input_clip = input_clip.permute(1, 0, 2, 3).contiguous().unsqueeze(0).to(device)

                visualize_input_clip(input_clip)

                with torch.no_grad():
                    outputs = action_model(input_clip)
                    probs = torch.nn.functional.softmax(outputs, dim=1)
                    pred_idx = torch.argmax(probs, dim=1).item()
                    confidence = probs[0][pred_idx].item()

                    if confidence > CONFIDENCE_THRESHOLD:
                        if pred_idx == 1: 
                            current_state = "THEFT!"
                            box_color = (0, 0, 255)
                        else:
                            current_state = "Normal"
                            box_color = (0, 255, 0)
                        prob_text = f"{confidence*100:.1f}%"
                    else:
                        current_state = "Uncertain"
                        box_color = (0, 255, 255)

            # --- 그리기 (Drawing) ---
            if person_box:
                # 1. 원본 YOLO 박스 (파란색 얇은 선) -> 비교용
                ox1, oy1, ox2, oy2 = person_box
                cv2.rectangle(frame, (ox1, oy1), (ox2, oy2), (255, 0, 0), 1)

                # 2. 확장된 박스 (실제 입력, 상태 색상)
                fx1, fy1, fx2, fy2 = final_box
                cv2.rectangle(frame, (fx1, fy1), (fx2, fy2), box_color, 2)
                
                label = f"{current_state} ({prob_text})"
                cv2.rectangle(frame, (fx1, fy1 - 30), (fx1 + 200, fy1), box_color, -1)
                cv2.putText(frame, label, (fx1, fy1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
                
                # 확장 비율 표시
                cv2.putText(frame, f"Padding: {BOX_PADDING_RATIO}", (fx1, fy2 + 20), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            cv2.putText(frame, f"Buffer: {len(frame_buffer)}/{NUM_SEGMENTS}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        else:
            cv2.putText(frame, "PAUSED", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 5)

        cv2.imshow("Action Recognition", frame)
        
        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'):
            break
        elif key == ord(' '):
            paused = not paused

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()