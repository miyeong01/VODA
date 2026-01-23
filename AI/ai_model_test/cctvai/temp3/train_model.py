# 모델을 학습하는 코드

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from ops.models import TSN  # TSN 모듈 (폴더가 있어야 함)

import cv2
import pandas as pd
import numpy as np
import os
import ast
from tqdm import tqdm

# ====================================================
# [1] 설정 (Configuration)
# ====================================================
CSV_PATH = "train_list_bigbox.csv"       # 전처리된 CSV 파일
WEIGHT_PATH = "TSM_kinetics_RGB_resnet50_shift8_blockres_avg_segment16_e50.pth" # 다운로드한 가중치
SAVE_DIR = "./checkpoints"                     # 모델 저장 경로

BATCH_SIZE = 8          # GPU 메모리에 맞춰 조절 (4~16)
NUM_EPOCHS = 20         # 학습 반복 횟수
LEARNING_RATE = 0.001   # 학습률 (Fine-tuning이므로 작게)
NUM_SEGMENTS = 8        # TSM은 보통 8 프레임 사용
IMG_SIZE = 224          # 입력 이미지 크기

# ====================================================
# [2] 데이터셋 클래스 (Union Box Crop 적용)
# ====================================================
class TheftTSMDataset(Dataset):
    def __init__(self, csv_file, num_segments=8, resize=(224, 224)):
        self.data = pd.read_csv(csv_file)
        self.num_segments = num_segments
        self.resize = resize
        
        # ImageNet 정규화 상수
        self.mean = np.array([0.485, 0.456, 0.406], dtype=np.float32) # RGB 순서
        self.std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        video_path = row['video_path']
        start_f = int(row['start_frame'])
        end_f = int(row['end_frame'])
        label = int(row['label'])
        
        # Box 파싱 ('[x1, y1, x2, y2]' 문자열 -> 리스트)
        try:
            box = ast.literal_eval(row['box'])
            if not isinstance(box, list) or len(box) != 4:
                box = None
        except:
            box = None

        frames = []
        cap = cv2.VideoCapture(video_path)
        
        # 프레임 샘플링 (구간 내에서 균등하게 num_segments개 추출)
        # 예: 32프레임 구간에서 -> [0, 4, 8, ... 28] 인덱스 선택
        total_frames = end_f - start_f
        if total_frames < self.num_segments:
            # 프레임 부족 시: 부족한 만큼 마지막 프레임 복사
            indices = list(range(start_f, end_f)) + [end_f-1] * (self.num_segments - total_frames)
        else:
            indices = np.linspace(start_f, end_f - 1, self.num_segments, dtype=int)

        for f_idx in indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
            ret, frame = cap.read()
            if not ret:
                # 읽기 실패 시 검은 화면 (비상용)
                frame = np.zeros((self.resize[1], self.resize[0], 3), dtype=np.uint8)
            else:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # BGR -> RGB
                
                # --- [핵심] Union Box Crop ---
                if box:
                    x1, y1, x2, y2 = map(int, box)
                    h, w = frame.shape[:2]
                    # 이미지 범위 내로 좌표 제한 (Clamping)
                    x1, y1 = max(0, x1), max(0, y1)
                    x2, y2 = min(w, x2), min(h, y2)
                    
                    if x2 > x1 and y2 > y1:
                        frame = frame[y1:y2, x1:x2] # 사람 부분만 자르기
                
                # 리사이즈 (224x224)
                frame = cv2.resize(frame, self.resize)

            # 정규화 (0~1 로 변환 후 ImageNet Mean/Std 적용)
            frame = frame.astype(np.float32) / 255.0
            frame = (frame - self.mean) / self.std
            frames.append(frame)
            
        cap.release()

        # Numpy -> Tensor 변환
        # (Time, Height, Width, Channel) -> (Channel, Time, Height, Width)
        # TSM은 보통 (Batch, Channel, Time, Height, Width) 입력을 받음
        frames = np.array(frames) # (T, H, W, C)
        frames = frames.transpose(3, 0, 1, 2) # (C, T, H, W)
        
        return torch.FloatTensor(frames), torch.tensor(label, dtype=torch.long)

# ====================================================
# [3] 모델 로드 함수 (Pre-trained 적용)
# ====================================================
def get_pretrained_tsm(num_classes=2, checkpoint_path=None):
    print(f"Initializing TSM (ResNet50)...")
    model = TSN(
        num_class=400, # 가중치 파일 구조에 맞춤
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

    if checkpoint_path and os.path.exists(checkpoint_path):
        print(f"Loading weights from {checkpoint_path}...")
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        
        state_dict = checkpoint['state_dict'] if 'state_dict' in checkpoint else checkpoint
        new_state_dict = {k.replace("module.", ""): v for k, v in state_dict.items()}
        
        # 가중치 로드 (Strict=True)
        model.load_state_dict(new_state_dict)
    else:
        print("⚠️ Warning: No Pre-trained weights found! Training from ImageNet.")

    # 마지막 FC 레이어 교체 (400 -> 2)
    in_features = model.new_fc.in_features
    model.new_fc = nn.Linear(in_features, num_classes)
    
    return model

# ====================================================
# [4] 학습 메인 함수
# ====================================================
def main():
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # 1. 데이터셋 로드
    print("Loading dataset...")
    train_dataset = TheftTSMDataset(CSV_PATH, num_segments=NUM_SEGMENTS)
    # Windows에서는 num_workers=0 권장 (OpenCV 충돌 방지)
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=0)

    # 2. 모델 준비
    model = get_pretrained_tsm(num_classes=2, checkpoint_path=WEIGHT_PATH)
    model = model.to(device)

    # 3. Optimizer & Loss
    # TSM 저자들은 SGD를 권장 (Momentum 0.9)
    # 처음엔 Feature Extractor(Backbone)는 약하게, FC는 강하게 학습하는 정책 사용 가능하지만
    # 여기선 간단히 전체 Fine-tuning 진행
    optimizer = optim.SGD(model.parameters(), lr=LEARNING_RATE, momentum=0.9, weight_decay=5e-4)
    criterion = nn.CrossEntropyLoss()
    
    # 학습률 스케줄러 (7 에포크마다 0.1배 감소)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=7, gamma=0.1)

    # 4. 학습 루프
    print(f"\nStart Training for {NUM_EPOCHS} epochs...")
    
    for epoch in range(NUM_EPOCHS):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        loop = tqdm(train_loader, desc=f"Epoch {epoch+1}/{NUM_EPOCHS}")
        
        for inputs, labels in loop:
            inputs = inputs.to(device) # Shape: (B, C, T, H, W)
            labels = labels.to(device) # Shape: (B,)

            # Optimizer 초기화
            optimizer.zero_grad()

            # 순전파
            outputs = model(inputs) 
            loss = criterion(outputs, labels)

            # 역전파
            loss.backward()
            optimizer.step()

            # 통계 업데이트
            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
            # 진행바 업데이트
            loop.set_postfix(loss=loss.item())

        scheduler.step() # 학습률 조정

        # 에포크 결과 출력
        epoch_loss = running_loss / len(train_loader)
        epoch_acc = 100 * correct / total
        print(f"Epoch {epoch+1} Result: Loss={epoch_loss:.4f}, Acc={epoch_acc:.2f}%")

        # 모델 저장 (Best Model or Every Epoch)
        # 매 에포크마다 저장 (이름에 epoch 번호 포함)
        filename = f"tsm_theft_ep{epoch+1}_acc{epoch_acc:.2f}_loss{epoch_loss:.4f}.pth"
        save_path = os.path.join(SAVE_DIR, f"{filename}.pth")
        torch.save(model.state_dict(), save_path)
        print(f" -> Checkpoint saved: {filename}")

    print("Training Finished!")

if __name__ == "__main__":
    main()