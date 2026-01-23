import os
import glob
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sklearn.model_selection import train_test_split
from tqdm import tqdm

# ================= [설정 구간] =================
DATA_PATH = "./processed_data_chunks" # 전처리된 데이터가 있는 폴더
MODEL_SAVE_PATH = "./best_lstm_model.pth"

# 하이퍼파라미터 (이 값을 조절하며 성능을 높여보세요)
INPUT_SIZE = 34      # (17개 관절 * 2개 좌표)
HIDDEN_SIZE = 64     # LSTM의 두뇌 크기 (128로 늘려도 됨)
NUM_LAYERS = 2       # LSTM 층을 몇 개 쌓을지
NUM_CLASSES = 3      # 0:Normal, 1:Theft, 2:Broken
LEARNING_RATE = 0.001
BATCH_SIZE = 32      # 한 번에 학습할 데이터 양
EPOCHS = 50          # 전체 데이터를 몇 번 반복 학습할지

# GPU 설정
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"🚀 Using Device: {device}")

# ================= [1. 데이터 로드 및 합치기] =================

def load_chunked_data(data_folder):
    print("📂 Loading data chunks...")
    
    x_files = sorted(glob.glob(os.path.join(data_folder, 'train_X_part*.npy')))
    y_files = sorted(glob.glob(os.path.join(data_folder, 'train_y_part*.npy')))
    
    if not x_files:
        print("❌ No data found!")
        return None, None
    
    X_list = []
    y_list = []
    
    for xf, yf in zip(x_files, y_files):
        X_list.append(np.load(xf))
        y_list.append(np.load(yf))
        
    # 모든 조각을 하나로 합침
    X_all = np.concatenate(X_list, axis=0)
    y_all = np.concatenate(y_list, axis=0)
    
    print(f"✅ Total Data Loaded: X={X_all.shape}, y={y_all.shape}")
    return X_all, y_all

# ================= [2. LSTM 모델 정의] =================

class ActionLSTM(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, num_classes):
        super(ActionLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM Layer
        # batch_first=True: 입력 데이터가 (batch, seq, feature) 형태임
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True, dropout=0.2)
        
        # Fully Connected Layer (결과 분류)
        self.fc = nn.Linear(hidden_size, num_classes)
        
    def forward(self, x):
        # 초기 hidden state와 cell state를 0으로 초기화
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(device)
        
        # LSTM 순전파
        # out shape: (batch_size, seq_length, hidden_size)
        out, _ = self.lstm(x, (h0, c0))
        
        # 마지막 타임스텝의 결과만 사용 (Many-to-One)
        out = out[:, -1, :] 
        
        # 최종 분류
        out = self.fc(out)
        return out

# ================= [3. 학습 메인 함수] =================

def main():
    # 1. 데이터 로드
    X_numpy, y_numpy = load_chunked_data(DATA_PATH)
    if X_numpy is None: return

    # 2. 학습셋(80%) / 검증셋(20%) 분리
    # stratify=y_numpy: 클래스 비율(정상/절도/파손)을 유지하며 자름
    X_train, X_val, y_train, y_val = train_test_split(
        X_numpy, y_numpy, test_size=0.2, random_state=42, stratify=y_numpy
    )

    # 3. Tensor 변환
    train_dataset = TensorDataset(torch.FloatTensor(X_train), torch.LongTensor(y_train))
    val_dataset = TensorDataset(torch.FloatTensor(X_val), torch.LongTensor(y_val))

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

    # 4. 모델 초기화
    model = ActionLSTM(INPUT_SIZE, HIDDEN_SIZE, NUM_LAYERS, NUM_CLASSES).to(device)
    
    # 손실함수와 최적화기법
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)

    # 5. 학습 루프 (Training Loop)
    best_acc = 0.0
    print("\n▶️ Start Training...")

    for epoch in range(EPOCHS):
        model.train() # 학습 모드
        train_loss = 0.0
        
        for inputs, labels in train_loader:
            inputs, labels = inputs.to(device), labels.to(device)
            
            optimizer.zero_grad()      # 기울기 초기화
            outputs = model(inputs)    # 예측
            loss = criterion(outputs, labels) # 오차 계산
            loss.backward()            # 역전파
            optimizer.step()           # 가중치 갱신
            
            train_loss += loss.item()

        # 검증 (Validation)
        model.eval() # 평가 모드
        correct = 0
        total = 0
        
        with torch.no_grad(): # 평가 때는 기울기 계산 안 함
            for inputs, labels in val_loader:
                inputs, labels = inputs.to(device), labels.to(device)
                outputs = model(inputs)
                _, predicted = torch.max(outputs.data, 1) # 가장 높은 확률의 클래스 선택
                total += labels.size(0)
                correct += (predicted == labels).sum().item()

        val_acc = 100 * correct / total
        avg_loss = train_loss / len(train_loader)
        
        print(f"Epoch [{epoch+1}/{EPOCHS}], Loss: {avg_loss:.4f}, Val Acc: {val_acc:.2f}%")

        # 성능이 좋아지면 모델 저장
        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), MODEL_SAVE_PATH)
            # print("  --> Model Saved!")

    print("\n" + "="*30)
    print(f"🏆 Training Finished! Best Accuracy: {best_acc:.2f}%")
    print(f"💾 Model saved to: {MODEL_SAVE_PATH}")
    print("="*30)

if __name__ == "__main__":
    main()