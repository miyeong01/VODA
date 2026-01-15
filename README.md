---

## 🧠 Human Emotion Recognition AI Model

실시간 화상 서비스 내에서 사용자의 표정을 분석하여 감정 상태를 피드백하기 위한 AI 모델 개발 프로젝트입니다. **AIHub의 고품질 데이터셋**과 **ResNet50 아키텍처**를 활용하여 전처리부터 학습까지 진행하였습니다.

---

## 📊 1. Dataset: AIHub 한국인 감정인식 데이터

학습의 신뢰도를 높이기 위해 한국인 얼굴 특성이 잘 반영된 **AIHub의 '복합 영상 데이터셋'**을 사용했습니다.

* **데이터 구성**: 한국인 남녀의 다양한 각도 및 조명 조건에서의 표정 이미지
* **분류 클래스 (7개)**:
| 기쁨 (Happy) | 당황 (Embarrassed) | 분노 (Angry) | 불안 (Anxious) |
| :---: | :---: | :---: | :---: |
| **상처 (Hurt)** | **슬픔 (Sad)** | **중립 (Neutral)** | |

---

## 🛠️ 2. Data Preprocessing & Augmentation

모델의 일반화 성능(Generalization)을 높이기 위해 원천 데이터를 학습에 적합한 형태로 가공했습니다.

* **이미지 리사이징**: ResNet50 입력 규격인  픽셀로 통일
* **데이터 정규화**: 픽셀 값을  범위로 스케일링하여 학습 안정성 확보
* **데이터 증강 (Augmentation)**:
* 실시간 화상 환경의 변수(각도 틀어짐, 거리 차이 등)를 고려하여 `Rotation`, `Width/Height Shift`, `Horizontal Flip` 적용


* **데이터 분할**: 전체 데이터를 학습(Train), 검증(Validation), 테스트(Test) 세트로 엄격히 분리하여 성능 평가

---

## 🏗️ 3. Model Architecture: ResNet50

깊은 신경망에서 발생하는 Gradient Vanishing 문제를 해결한 **ResNet50** 모델을 기반으로 **전이 학습(Transfer Learning)**을 수행했습니다.

* **Backbone**: ImageNet으로 사전 학습된(Pre-trained) **ResNet50** 사용
* **Custom Layers**:
* `GlobalAveragePooling2D`: 특성 맵의 공간적 정보를 압축
* `Dense (Fully Connected)`: 7개 감정 클래스 분류를 위한 Softmax 활성화 함수 적용


* **컴파일 설정**:
* **Loss Function**: 다중 분류를 위한 
* **Optimizer**: 학습률 최적화를 위한 **Adam** 알고리즘
* **Metric**: Accuracy (정확도)



---

## 📈 4. Training Results & Optimization

Google Colab 환경에서 GPU를 활용하여 효율적인 학습을 진행했습니다.

* **학습 결과 모니터링**:
* 학습 횟수(Epoch)가 거듭될수록 Loss는 하향 곡선을, Accuracy는 상향 곡선을 그리며 안정적으로 수렴함을 확인.
* Overfitting(과적합) 방지를 위해 Early Stopping 및 Model Checkpoint 전략 활용.


* **평가 지표**: Confusion Matrix를 통해 특정 감정(예: 당황 vs 불안) 간의 혼동 여부를 분석하고 데이터 균형 조정.

---


## 🔗 관련 자원

* **Source Code**: [GitHub - AIPractice Repository](https://github.com/comhappy/ssafy_2_1_project_AIPractice)
* **Development Stack**: `Python`, `TensorFlow`, `Keras`, `OpenCV`, `Pandas`

---