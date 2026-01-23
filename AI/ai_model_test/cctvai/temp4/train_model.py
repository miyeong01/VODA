import sys, os
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler
from ops.models import TSN 

import cv2
import pandas as pd
import numpy as np
import glob
from tqdm import tqdm



# --- 설정 ---
CSV_PATH = "./temp4/dataset_crops/train_list_crops.csv"  # 방금 만든 CSV
WEIGHT_PATH = "TSM_kinetics_RGB_resnet50_shift8_blockres_avg_segment16_e50.pth"
SAVE_DIR = "./temp4/checkpoints_crop"
BATCH_SIZE = 8        # 이미지가 작아져서 배치를 훨씬 키울 수 있음! (8 -> 32)
NUM_EPOCHS = 10
LEARNING_RATE = 0.001
NUM_SEGMENTS = 16

class CroppedFrameDataset(Dataset):
    def __init__(self, csv_file):
        self.data = pd.read_csv(csv_file)
        # Normalization Info
        self.mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        self.std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        clip_path = row['clip_path']
        label = int(row['label'])
        
        frames = []
        for i in range(NUM_SEGMENTS):
            # 파일명 규칙에 맞게 로드
            img_path = os.path.join(clip_path, f"img_{i:02d}.jpg")
            try:
                # 이미 리사이즈되어 있으므로 바로 로드
                frame = cv2.imread(img_path)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            except:
                # 파일 깨짐 방지용 블랙 프레임
                frame = np.zeros((224, 224, 3), dtype=np.uint8)
            
            # 정규화
            frame = frame.astype(np.float32) / 255.0
            frame = (frame - self.mean) / self.std
            frames.append(frame)

        # (T, H, W, C) -> (C, T, H, W)
        frames = np.array(frames).transpose(3, 0, 1, 2)
        
        # [핵심 수정] .contiguous() 추가하여 메모리 재정렬
        return torch.from_numpy(frames).float().contiguous(), label

def main():
    if not os.path.exists(SAVE_DIR): os.makedirs(SAVE_DIR)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    
    # 데이터셋 로드
    dataset = CroppedFrameDataset(CSV_PATH)
    # num_workers=4 로 설정해도 안전 (이미지 파일 읽기는 충돌 적음)
    dataloader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=0, pin_memory=False)
    
    # 모델 로드
    print("Loading Model...")
    model = TSN(num_class=400, num_segments=NUM_SEGMENTS, modality='RGB', 
                base_model='resnet50', consensus_type='avg', is_shift=True, 
                shift_div=8, dropout=0.5, img_feature_dim=256, pretrain='imagenet')
    
    # 가중치 로드
    checkpoint = torch.load(WEIGHT_PATH, map_location='cpu')
    state_dict = {k.replace("module.", ""): v for k, v in checkpoint['state_dict'].items()}
    model.load_state_dict(state_dict)
    
    model.new_fc = nn.Linear(model.new_fc.in_features, 2)
    model = model.to(device)
    
    optimizer = optim.SGD(model.parameters(), lr=LEARNING_RATE, momentum=0.9)
    criterion = nn.CrossEntropyLoss()
    scaler = torch.amp.GradScaler('cuda')

    print("Start Training...")
    
    for epoch in range(NUM_EPOCHS):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        loop = tqdm(dataloader, desc=f"Epoch {epoch+1}")
        
        for inputs, labels in loop:
            inputs, labels = inputs.to(device, non_blocking=True), labels.to(device, non_blocking=True)
            
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                outputs = model(inputs)
                loss = criterion(outputs, labels)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            
            running_loss += loss.item()
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            loop.set_postfix(loss=loss.item())
            
        acc = 100 * correct / total
        print(f"Epoch {epoch+1}: Loss={running_loss/len(dataloader):.4f}, Acc={acc:.2f}%")
        torch.save(model.state_dict(), os.path.join(SAVE_DIR, f"epoch_{epoch+1}_Acc={acc:.2f}.pth"))

if __name__ == "__main__":
    main()