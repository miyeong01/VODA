import cv2
import numpy as np
import torch
import torch.nn as nn
from ultralytics import YOLO
from collections import deque

# ================= [설정 구간] =================
LSTM_MODEL_PATH = "./best_lstm_model.pth" # 학습된 모델 경로
YOLO_MODEL_NAME = 'yolo11s-pose.pt'       # 사용한 YOLO 모델

# 데이터 소스 (0: 웹캠, "video.mp4": 동영상 파일)
VIDEO_SOURCE = 0 
# VIDEO_SOURCE = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_03.이상행동_08.파손\C_3_8_3_BU_SMA_08-30_13-51-31_CC_RGB_DF2_M1.mp4" 

# 하이퍼파라미터 (학습할 때와 똑같아야 함)
INPUT_SIZE = 34
HIDDEN_SIZE = 64
NUM_LAYERS = 2
NUM_CLASSES = 3
SEQUENCE_LENGTH = 30

# 클래스 정의
CLASSES = ['Normal', 'Theft', 'Broken']
COLORS = [(0, 255, 0), (0, 0, 255), (0, 165, 255)] # 녹색, 빨강, 주황

# GPU 설정
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"🚀 Inference Device: {device}")

# ================= [1. 모델 클래스 정의] =================
# 주의: 학습 코드(train.py)에 있는 클래스 정의와 토씨 하나 틀리지 않고 똑같아야 합니다.

class ActionLSTM(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, num_classes):
        super(ActionLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True, dropout=0.2)
        self.fc = nn.Linear(hidden_size, num_classes)
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(device)
        out, _ = self.lstm(x, (h0, c0))
        out = out[:, -1, :] 
        out = self.fc(out)
        return out

# ================= [2. 모델 로드] =================

# LSTM 모델 로드
lstm_model = ActionLSTM(INPUT_SIZE, HIDDEN_SIZE, NUM_LAYERS, NUM_CLASSES).to(device)
lstm_model.load_state_dict(torch.load(LSTM_MODEL_PATH, map_location=device))
lstm_model.eval() # 평가 모드 전환 (Dropout 끔)
print("✅ LSTM Model Loaded!")

# YOLO 모델 로드
yolo_model = YOLO(YOLO_MODEL_NAME)
yolo_model.to('cuda')
print("✅ YOLO Model Loaded!")

# ================= [3. 실시간 추론 루프] =================

def main():
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    
    # 최근 30프레임의 데이터를 저장할 큐 (FIFO)
    buffer = deque(maxlen=SEQUENCE_LENGTH)
    
    # 화면 크기 등 설정
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"▶️ Video Started ({width}x{height})")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        # 1. YOLO 추론 (GPU)
        results = yolo_model.predict(frame, conf=0.5, verbose=False, device=0)
        
        # 사람이 감지되었는지 확인
        if len(results[0].boxes) > 0 and len(results[0].keypoints) > 0:
            # 가장 확신이 높은(첫번째) 사람만 가져옴 (다인 추적은 로직 추가 필요)
            idx = 0 
            
            # Bounding Box
            box = results[0].boxes.xyxy.cpu().numpy()[idx]
            x1, y1, x2, y2 = map(int, box)
            
            # Keypoints
            kpts = results[0].keypoints.xy.cpu().numpy()[idx] # (17, 2)
            
            # 2. 전처리 (사람 중심 정규화 - 학습 코드와 동일해야 함)
            box_w = max(x2 - x1, 1e-6)
            box_h = max(y2 - y1, 1e-6)
            
            normalized_kpts = np.copy(kpts)
            normalized_kpts[:, 0] = (kpts[:, 0] - x1) / box_w
            normalized_kpts[:, 1] = (kpts[:, 1] - y1) / box_h
            normalized_kpts = np.clip(normalized_kpts, 0.0, 1.0)
            
            # 버퍼에 추가 (Flatten)
            buffer.append(normalized_kpts.flatten())
            
            # 3. 행동 예측 (버퍼가 30개 꽉 찼을 때만 수행)
            label_text = "Analyzing..."
            color = (200, 200, 200)
            
            if len(buffer) == SEQUENCE_LENGTH:
                # Tensor 변환: (1, 30, 34)
                input_tensor = torch.FloatTensor(np.array(buffer)).unsqueeze(0).to(device)
                
                with torch.no_grad():
                    outputs = lstm_model(input_tensor)
                    probabilities = torch.softmax(outputs, dim=1).cpu().numpy()[0]
                    predicted_class = np.argmax(probabilities)
                    confidence = probabilities[predicted_class]

                # 결과 텍스트 설정
                class_name = CLASSES[predicted_class]
                color = COLORS[predicted_class]
                label_text = f"{class_name} ({confidence*100:.1f}%)"
                
                # 확률 그래프 그리기 (화면 왼쪽 상단)
                for i, prob in enumerate(probabilities):
                    text = f"{CLASSES[i]}: {prob*100:.1f}%"
                    cv2.putText(frame, text, (10, 30 + i*30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLORS[i], 2)
                    # 막대 그래프
                    cv2.rectangle(frame, (120, 15 + i*30), (120 + int(prob*200), 35 + i*30), COLORS[i], -1)

                # 경고 메시지 (절도/파손 시)
                if predicted_class != 0 and confidence > 0.8:
                    cv2.putText(frame, f"WARNING: {class_name.upper()}!", (50, 100), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
                    cv2.rectangle(frame, (0,0), (width, height), (0,0,255), 10) # 빨간 테두리 깜빡임 효과

            # 4. 시각화 (박스 그리기)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label_text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

        else:
            # 사람이 없으면 버퍼 초기화 (행동 끊김)
            if len(buffer) > 0: buffer.popleft() 
            cv2.putText(frame, "No Person", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

        cv2.imshow('CCTV AI Action Detection', frame)
        
        # 'q' 키를 누르면 종료
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()