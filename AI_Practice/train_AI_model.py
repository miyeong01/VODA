import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, accuracy_score
from sklearn.utils import shuffle
from sklearn.preprocessing import StandardScaler
import joblib

# 1. 데이터 로드(test, train csv 파일로드)
df1 = pd.read_csv("fer2013_blendshapes_4class.csv")
df2 = pd.read_csv("fer2013_blendshapes_CKdataset.csv")

# 1.5 두 데이터프레임 합치기
df_combined = pd.concat([df1, df2], ignore_index=True)
df_combined = shuffle(df_combined, random_state=42)

# 2. 특징(X)과 정답(y) 분리
X = df_combined.drop('label', axis=1)
y = df_combined['label']

# 3. 학습/테스트 데이터 분리 (8:2)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. 데이터 표준화 (Standardization)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# 3. 신경망 모델(MLP) 생성
# verbose=True를 설정하면 터미널에서 실시간으로 loss 변화를 볼 수 있습니다.
model = MLPClassifier(
    hidden_layer_sizes=(256, 128, 64), 
    max_iter=500,           # 최대 Epoch 수
    alpha=0.0001,           # 규제 파라미터
    solver='adam',          # 최적화 알고리즘
    random_state=42,
    verbose=True            # 학습 과정을 출력
)

# 4. 모델 학습
model.fit(X_train, y_train)

# 5. 성능 평가
y_pred = model.predict(X_test)
print(f"\n최종 정확도: {accuracy_score(y_test, y_pred)}")
print(classification_report(y_test, y_pred))

# 6. Loss Curve (Epoch에 따른 Loss) 시각화
plt.figure(figsize=(10, 6))
plt.plot(model.loss_curve_)
plt.title("Model Loss Curve (MLP Training)")
plt.xlabel("Epochs")
plt.ylabel("Loss")
plt.grid(True)
plt.show()

# 7. 모델 저장
joblib.dump(model, 'emotion_mlp_model.pkl')