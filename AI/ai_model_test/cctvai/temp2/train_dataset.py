import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader


import cv2
import torch
import numpy as np
import pandas as pd
import xml.etree.ElementTree as ET
import os
from torch.utils.data import Dataset, DataLoader

class TheftTSMDataset(Dataset):
    def __init__(self, csv_file, num_segments=8, transform=None):
        self.data = pd.read_csv(csv_file)
        self.num_segments = num_segments
        self.transform = transform
        self.resize_h = 224
        self.resize_w = 224

    def __len__(self):
        return len(self.data)
    
    def get_person_box_from_xml(self, xml_path, frame_idx):
        if not os.path.exists(xml_path): return None

        # (성능 팁: 실제로는 학습 전에 이 좌표들을 미리 CSV에 저장해두는 것이 훨씬 빠릅니다)
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            
            x_coords = []
            y_coords = []
            
            # [수정된 로직] 태그 이름 상관없이 frame 속성이 있는 모든 자식 노드 검사
            for track in root.findall(".//track"):
                # 사람 관련 라벨인지 체크하고 싶다면 여기에 body_keywords 로직 추가 가능
                # 여기서는 일단 해당 프레임에 잡히는 모든 객체를 후보로 둡니다.
                
                for child in list(track):
                    if str(child.get("frame")) == str(frame_idx):
                        # points="x,y,x,y" 형태 파싱
                        if child.get("points"):
                            pts = child.get("points").split(',')
                            for i in range(0, len(pts), 2):
                                x_coords.append(float(pts[i]))
                                y_coords.append(float(pts[i+1]))
                        # box (xtl, ytl, xbr, ybr) 형태 파싱
                        elif child.get("xtl"):
                            x_coords.append(float(child.get("xtl")))
                            x_coords.append(float(child.get("xbr")))
                            y_coords.append(float(child.get("ytl")))
                            y_coords.append(float(child.get("ybr")))
            
            if not x_coords:
                return None
                
            min_x, max_x = min(x_coords), max(x_coords)
            min_y, max_y = min(y_coords), max(y_coords)
            return (min_x, min_y, max_x, max_y)

        except Exception:
            return None

    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        video_path = row['video_path']
        
        # [수정] XML 경로 유추 (확장자 대소문자 대응)
        base_path = os.path.splitext(video_path)[0]
        xml_path = base_path + ".xml"
        
        start_f = int(row['start_frame'])
        end_f = int(row['end_frame'])
        label = int(row['label'])

        cap = cv2.VideoCapture(video_path)
        total_frames_in_clip = end_f - start_f
        
        if total_frames_in_clip < 1: # 예외처리
            indices = [start_f] * self.num_segments
        elif total_frames_in_clip < self.num_segments:
            indices = np.linspace(start_f, end_f, total_frames_in_clip, dtype=int)
            indices = np.pad(indices, (0, self.num_segments - len(indices)), mode='edge')
        else:
            indices = np.linspace(start_f, end_f - 1, self.num_segments, dtype=int)
            
        frames = []
        for f_idx in indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
            ret, frame = cap.read()
            if not ret:
                # 읽기 실패 시 검은 화면 (224x224)
                frame = np.zeros((self.resize_h, self.resize_w, 3), dtype=np.uint8)
            else:
                # 1. 사람 크롭 시도
                bbox = self.get_person_box_from_xml(xml_path, f_idx)
                
                if bbox:
                    min_x, min_y, max_x, max_y = bbox
                    h, w, _ = frame.shape
                    
                    pad_x = (max_x - min_x) * 0.3
                    pad_y = (max_y - min_y) * 0.3
                    
                    x1 = int(max(0, min_x - pad_x))
                    y1 = int(max(0, min_y - pad_y))
                    x2 = int(min(w, max_x + pad_x))
                    y2 = int(min(h, max_y + pad_y))
                    
                    # 크롭 적용
                    frame = frame[y1:y2, x1:x2]
                
                # 2. 리사이즈 (크롭 실패했으면 원본 리사이즈)
                if frame.size == 0: # 크롭하다가 이상해진 경우 대비
                     frame = np.zeros((self.resize_h, self.resize_w, 3), dtype=np.uint8)
                else:
                    frame = cv2.resize(frame, (self.resize_w, self.resize_h))
                    
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            frames.append(frame)
        cap.release()
        
        # (T, H, W, C) -> (T, C, H, W) -> (C, T, H, W) [TSM 구현체에 따라 다름, 여기선 일반적인 Video Tensor]
        tensor = torch.FloatTensor(np.array(frames))
        tensor = tensor.permute(3, 0, 1, 2) # (C, T, H, W) 
        tensor /= 255.0 
        
        return tensor, torch.tensor(label, dtype=torch.long)




# 1. 데이터셋 준비
# (위에서 정의한 클래스 사용)
csv_path = "./temp2/filtered_dataset_training.csv" # 생성한 csv 경로
train_dataset = TheftTSMDataset(csv_path, num_segments=8)
train_loader = DataLoader(train_dataset, batch_size=8, shuffle=True, num_workers=0) # 윈도우라면 workers=0

# 2. 모델 불러오기 (TSM 또는 대안 모델)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Device: {device}")

try:
    # TSM 코드가 프로젝트 폴더에 있다면
    from ops.models import TSM
    print("Loading TSM Model...")
    model = TSM(num_class=2, num_segments=8, modality='RGB',
                base_model='resnet50', consensus_type='avg',
                is_shift=True, dropout=0.5)
except ImportError:
    # TSM 파일이 없으면 PyTorch 기본 3D ResNet 사용 (테스트용)
    print("TSM module not found. Using torchvision R3D_18 instead.")
    import torchvision.models as models
    model = models.video.r3d_18(weights=models.video.R3D_18_Weights.KINETICS400_V1)
    model.fc = nn.Linear(model.fc.in_features, 2) # 클래스 2개(정상, 절도)로 변경

model = model.to(device)

# 3. 학습 설정
criterion = nn.CrossEntropyLoss()
optimizer = optim.SGD(model.parameters(), lr=0.001, momentum=0.9, weight_decay=5e-4)

# 4. 학습 루프
num_epochs = 10

for epoch in range(num_epochs):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    
    print(f"\nEpoch {epoch+1}/{num_epochs} Start...")
    
    for i, (inputs, labels) in enumerate(train_loader):
        # inputs shape: (Batch, C, T, H, W)
        inputs = inputs.to(device)
        labels = labels.to(device)
        
        # TSM 모델에 따라 입력 차원 순서가 다를 수 있음
        # TSM 구현체는 보통 (B, T, C, H, W)를 원하므로 필요시 permute
        # inputs = inputs.permute(0, 2, 1, 3, 4) # (B, C, T, H, W) -> (B, T, C, H, W) 
        
        optimizer.zero_grad()
        
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        
        # 정확도 계산
        _, predicted = torch.max(outputs.data, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()
        
        if i % 10 == 0:
            print(f"  Step [{i}/{len(train_loader)}] Loss: {loss.item():.4f}")

    epoch_acc = 100 * correct / total
    print(f"Epoch {epoch+1} Finished. Avg Loss: {running_loss/len(train_loader):.4f}, Acc: {epoch_acc:.2f}%")
    
# 모델 저장
torch.save(model.state_dict(), f"theft_detection_epoch_{epoch+1}.pth")

print("Training Complete!")