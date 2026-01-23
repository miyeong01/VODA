import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler # [추가] AMP 모듈
from ops.models import TSN

import cv2
import pandas as pd
import numpy as np
import os
import ast
from tqdm import tqdm

# ====================================================
# [1] 설정 (Configuration)
# ====================================================
CSV_PATH = "train_list_bigbox.csv"
WEIGHT_PATH = "TSM_kinetics_RGB_resnet50_shift8_blockres_avg_segment16_e50.pth"
SAVE_DIR = "./checkpoints"

BATCH_SIZE = 16          # [수정] AMP 쓰면 메모리가 남으므로 8 -> 16으로 증가 시도
NUM_EPOCHS = 20
LEARNING_RATE = 0.001
NUM_SEGMENTS = 16        # 속도를 위해 8로 줄이는 것 추천 (단, 모델 구조 확인 필요)
IMG_SIZE = 224

# ====================================================
# [2] 데이터셋 클래스 (OpenCV 최적화)
# ====================================================
# [수정된 데이터셋 클래스]
class TheftTSMDataset(Dataset):
    def __init__(self, csv_file, num_segments=8, resize=(224, 224), root_dir="extracted_frames"):
        self.data = pd.read_csv(csv_file)
        self.num_segments = num_segments
        self.resize = resize
        self.root_dir = root_dir # 이미지가 풀려있는 폴더
        self.mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        self.std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        video_path_origin = row['video_path']
        
        # 원본 영상 경로에서 파일명만 따와서 이미지 폴더 찾기
        filename = os.path.splitext(os.path.basename(video_path_origin))[0]
        image_dir = os.path.join(self.root_dir, filename)
        
        start_f = int(row['start_frame'])
        end_f = int(row['end_frame'])
        label = int(row['label'])
        
        # Box 파싱
        try:
            box = ast.literal_eval(row['box'])
            if not isinstance(box, list) or len(box) != 4: box = None
        except: box = None

        frames = []
        
        # 프레임 인덱스 결정
        total_frames = end_f - start_f
        if total_frames < 1:
             indices = [start_f] * self.num_segments
        elif total_frames < self.num_segments:
            indices = list(range(start_f, end_f)) + [end_f-1] * (self.num_segments - total_frames)
        else:
            indices = np.linspace(start_f, end_f - 1, self.num_segments, dtype=int)

        for f_idx in indices:
            # [핵심 변경] mp4 seek 대신 jpg 파일 읽기
            # 전처리할 때 0번부터 저장했으므로 그대로 사용 (혹시 전처리가 1번부터면 f_idx+1 주의)
            img_name = f"frame_{f_idx:06d}.jpg"
            img_path = os.path.join(image_dir, img_name)
            
            # 이미지 읽기
            frame = cv2.imread(img_path)
            
            if frame is None:
                # 이미지가 없으면 검은 화면 (에러 방지)
                frame = np.zeros((self.resize[1], self.resize[0], 3), dtype=np.uint8)
            else:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Box Crop
                if box:
                    x1, y1, x2, y2 = map(int, box)
                    h, w = frame.shape[:2]
                    x1, x2 = np.clip([x1, x2], 0, w)
                    y1, y2 = np.clip([y1, y2], 0, h)
                    if x2 > x1 and y2 > y1: frame = frame[y1:y2, x1:x2]
                
                frame = cv2.resize(frame, self.resize)

            frame = frame.astype(np.float32) / 255.0
            frame = (frame - self.mean) / self.std
            frames.append(frame)
            
        frames = np.array(frames).transpose(3, 0, 1, 2)
        return torch.from_numpy(frames), label
    
    
def get_pretrained_tsm(num_classes=2, checkpoint_path=None):
    print(f"Initializing TSM...")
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

    if checkpoint_path and os.path.exists(checkpoint_path):
        print(f"Loading weights...")
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        state_dict = checkpoint['state_dict'] if 'state_dict' in checkpoint else checkpoint
        new_state_dict = {k.replace("module.", ""): v for k, v in state_dict.items()}
        model.load_state_dict(new_state_dict)
    
    in_features = model.new_fc.in_features
    model.new_fc = nn.Linear(in_features, num_classes)
    return model

# ====================================================
# [4] 학습 메인 함수 (AMP 적용)
# ====================================================
def main():
    if not os.path.exists(SAVE_DIR): os.makedirs(SAVE_DIR)
    
    # 1. 벤치마크 모드 켜기 (속도 향상)
    torch.backends.cudnn.benchmark = True
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # 2. num_workers 설정 (Windows는 0이 안전하지만, 속도를 위해 2~4 시도)
    # 에러나면 0으로 바꾸세요.
    NUM_WORKERS = 4 
    print(f"Loading dataset with {NUM_WORKERS} workers...")
    
    train_dataset = TheftTSMDataset(CSV_PATH, num_segments=NUM_SEGMENTS)
    train_loader = DataLoader(
        train_dataset, 
        batch_size=BATCH_SIZE, 
        shuffle=True, 
        num_workers=NUM_WORKERS, 
        pin_memory=True,  # [추가] GPU 전송 속도 향상
        persistent_workers=(NUM_WORKERS > 0) # [추가] 에포크마다 워커 재생성 방지
    )

    model = get_pretrained_tsm(num_classes=2, checkpoint_path=WEIGHT_PATH)
    model = model.to(device)

    optimizer = optim.SGD(model.parameters(), lr=LEARNING_RATE, momentum=0.9, weight_decay=5e-4)
    criterion = nn.CrossEntropyLoss()
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=7, gamma=0.1)

    # [추가] AMP Scaler
    scaler = GradScaler()

    print(f"\nStart Training with AMP...")
    
    for epoch in range(NUM_EPOCHS):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        loop = tqdm(train_loader, desc=f"Epoch {epoch+1}")
        
        for inputs, labels in loop:
            # non_blocking=True 추가
            inputs, labels = inputs.to(device, non_blocking=True), labels.to(device, non_blocking=True)
            
            optimizer.zero_grad()

            # [핵심] AMP 적용 (float16 연산)
            with autocast():
                outputs = model(inputs)
                loss = criterion(outputs, labels)

            # [핵심] Scaler를 통한 역전파
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()

            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
            loop.set_postfix(loss=loss.item())

        scheduler.step()
        epoch_acc = 100 * correct / total
        print(f"Result: Loss={running_loss/len(train_loader):.4f}, Acc={epoch_acc:.2f}%")
        
        # 저장
        filename = f"tsm_ep{epoch+1}_acc{epoch_acc:.2f}.pth"
        torch.save(model.state_dict(), os.path.join(SAVE_DIR, filename))

if __name__ == "__main__":
    main()