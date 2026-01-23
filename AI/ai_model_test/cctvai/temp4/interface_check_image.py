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
VIDEO_SOURCE = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_03.이상행동_12.절도\C_3_12_1_BU_SMA_08-28_13-50-59_CD_RGB_DF2_M1.mp4"
# VIDEO_SOURCE = 0 

# 모델 설정 (학습 때와 동일해야 함)
NUM_SEGMENTS = 16
NUM_CLASSES = 2
IMG_SIZE = 224       # 전처리 코드의 RESIZE_SIZE와 동일
CONFIDENCE_THRESHOLD = 0.7  # 이 확률 이상일 때만 '절도'로 판정

# [중요] 몇 프레임마다 버퍼에 넣을지 (전처리 코드의 linspace 효과 흉내)
# 1이면 너무 빠름, 3~5 추천
FRAME_INTERVAL = 3 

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

# ====================================================
# [NEW] 입력 데이터 시각화 함수 (역정규화 포함)
# ====================================================
def visualize_input_clip(input_tensor):
    """
    모델에 들어가는 (1, C, T, H, W) 텐서를 
    사람이 볼 수 있는 4x4 그리드 이미지로 변환하여 보여줌
    """
    try:
        # 1. 텐서 차원 변경: (1, 3, 16, 224, 224) -> (16, 224, 224, 3)
        if input_tensor.dim() == 5:
            frames = input_tensor.squeeze(0).permute(1, 2, 3, 0).cpu().numpy()
        else:
            frames = input_tensor.permute(1, 2, 3, 0).cpu().numpy()
            
        if frames.shape[0] == 0: return

        # 2. 역정규화 (Denormalization) 설정
        mean = np.array([0.485, 0.456, 0.406])
        std = np.array([0.229, 0.224, 0.225])
        
        grid_rows = []
        h, w = frames.shape[1], frames.shape[2]
        blank_image = np.zeros((h, w, 3), dtype=np.uint8) # 빈칸 채우기용

        # 3. 16개 프레임을 4개씩 묶어서 그리드 생성
        for i in range(0, 16, 4): 
            row_imgs = []
            for j in range(4):
                idx = i + j
                if idx < frames.shape[0]:
                    img = frames[idx]
                    
                    # (Pixel * std) + mean -> 0~1 범위 복구
                    img = (img * std) + mean
                    img = np.clip(img, 0, 1) # 값 보정
                    
                    # 0~255 변환 및 BGR로 변경 (화면 표시용)
                    img = (img * 255).astype(np.uint8)
                    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
                    
                    # 순서 번호 표시
                    cv2.putText(img, f"{idx+1}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                    cv2.rectangle(img, (0,0), (w-1, h-1), (0, 255, 0), 2)
                    row_imgs.append(img)
                else:
                    row_imgs.append(blank_image)
            
            grid_rows.append(np.hstack(row_imgs))
        
        # 4. 최종 이미지 생성
        final_grid = np.vstack(grid_rows)
        final_grid = cv2.resize(final_grid, (600, 600)) # 보기 편하게 사이즈 조절
        
        cv2.imshow("Debug: Input Clip", final_grid)

    except Exception as e:
        print(f"Visualization Error: {e}")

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

    # [추가] 일시정지 상태 변수
    paused = False

    print("🚀 Inference Started...")
    print("Commands:")
    print("  [Space] : Pause / Resume")
    print("  [q]     : Quit")

    while True:
        # =========================================================
        # [수정] 일시 정지 로직 (Paused 상태면 프레임 읽기 건너뜀)
        # =========================================================
        if not paused:
            ret, frame = cap.read()
            if not ret:
                print("Video Finished. Rewinding...")
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                frame_buffer.clear()
                frame_cnt = 0
                continue
            
            # 카운트 및 로직은 영상이 재생 중일 때만 실행
            frame_cnt += 1

            # --- YOLO ---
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

            # --- Crop & Buffer ---
            if person_box and (frame_cnt % FRAME_INTERVAL == 0):
                x1, y1, x2, y2 = person_box
                h, w = frame.shape[:2]

                x1, x2 = np.clip([x1, x2], 0, w)
                y1, y2 = np.clip([y1, y2], 0, h)

                if x2 > x1 and y2 > y1:
                    cropped = frame[y1:y2, x1:x2]
                    input_tensor = preprocess_frame(cropped)
                    frame_buffer.append(input_tensor)

            # --- Inference & Visualize ---
            if len(frame_buffer) == NUM_SEGMENTS:
                input_clip = torch.stack(list(frame_buffer))
                input_clip = input_clip.permute(1, 0, 2, 3).contiguous().unsqueeze(0).to(device)

                # 시각화 (일시정지 중에는 마지막 상태 유지됨)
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

            # --- Draw UI (박스 및 텍스트) ---
            # 영상 재생 중일 때만 박스 업데이트
            if person_box:
                x1, y1, x2, y2 = person_box
                cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
                label = f"{current_state} ({prob_text})"
                cv2.rectangle(frame, (x1, y1 - 30), (x1 + 200, y1), box_color, -1)
                cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

            cv2.putText(frame, f"Buffer: {len(frame_buffer)}/{NUM_SEGMENTS}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # =========================================================
        # [수정] 일시 정지 상태 표시 (PAUSED 텍스트)
        # =========================================================
        else:
            # Paused 상태일 때는 'frame' 변수에 마지막 프레임이 남아있음
            # 화면 중앙에 빨간색으로 PAUSED 표시
            cv2.putText(frame, "PAUSED", (50, 200), 
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 5)
            pass

        # 화면 출력 (재생 중이든 일시 정지든 화면은 계속 보여줘야 함)
        cv2.imshow("Action Recognition", frame)

        # =========================================================
        # [수정] 키 입력 처리
        # =========================================================
        key = cv2.waitKey(30) & 0xFF  # 30ms 대기
        
        if key == ord('q'):         # q: 종료
            break
        elif key == ord(' '):       # Space: 일시정지 토글
            paused = not paused
            print(f"State Changed: {'PAUSED' if paused else 'RUNNING'}")

    cap.release()
    cv2.destroyAllWindows()
    

if __name__ == "__main__":
    main()