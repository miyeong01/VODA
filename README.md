## 🌐 WebRTC (Web Real-Time Communication)

WebRTC는 별도의 플러그인 없이 브라우저 간에 데이터(음성, 영상, 파일)를 **P2P(Peer to Peer)** 방식으로 실시간 교환하는 기술입니다.

### 1. 핵심 연결 과정

WebRTC는 직접 연결을 위해 다음과 같은 단계별 과정을 거칩니다.

| 단계 | 기술 명칭 | 설명 |
| --- | --- | --- |
| **탐색 (Signaling)** | **SDP** | 자신의 미디어 사양(해상도, 코덱 등) 정보를 교환합니다. (WebSocket 등 활용) |
| **문 열기 (NAT Traversal)** | **ICE** | 기기 간 최적의 통신 경로를 찾는 프레임워크입니다. |
| **주소 찾기** | **STUN** | 자신의 공인 IP 주소를 확인하여 상대방에게 전달합니다. |
| **중계** | **TURN** | P2P 연결이 불가능한 방화벽 환경에서 데이터를 중계합니다. (서버 비용 발생) |

### 2. 구현 예시

#### 🔹 Client Side (JavaScript)

```javascript
const pc = new RTCPeerConnection({
    iceServers: [{ urls: 'stun:stun.l.google.com:19302' }] 
});

// 1. 미디어 스트림 획득 및 트랙 추가
navigator.mediaDevices.getUserMedia({ video: true, audio: true })
    .then(stream => {
        document.getElementById('localVideo').srcObject = stream;
        stream.getTracks().forEach(track => pc.addTrack(track, stream));
    });

// 2. ICE Candidate 생성 시 시그널링 서버로 전송
pc.onicecandidate = (event) => {
    if (event.candidate) sendMessage({ type: 'candidate', candidate: event.candidate });
};

// 3. Offer 생성 및 전달
async function createOffer() {
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    sendMessage({ type: 'offer', sdp: offer });
}

```

#### 🔹 Server Side (Spring Boot / Java)

```java
@Component
public class WebRTCSigalingHandler extends TextWebSocketHandler {
    private static final List<WebSocketSession> sessions = new CopyOnWriteArrayList<>();

    @Override
    public void handleTextMessage(WebSocketSession session, TextMessage message) throws Exception {
        // 본인을 제외한 모든 클라이언트에게 신호(SDP, Candidate)를 브로드캐스팅
        for (WebSocketSession webSocketSession : sessions) {
            if (webSocketSession.isOpen() && !session.getId().equals(webSocketSession.getId())) {
                webSocketSession.sendMessage(message);
            }
        }
    }
}

```
---

## ⚙️ 협업 효율화를 위한 자동화 (DevOps)

### 1. 일일 회고 자동화

* **Stack:** Notion API + GitHub Actions + Mattermost Webhook
* **Flow:** Notion에 작성한 회고 데이터 추출 → GitHub Actions 스케줄링 실행 → Mattermost 알림 채널 자동 전송.
* **성과:** '작성 > 캡처 > 전송'의 번거로운 과정을 자동화하여 기록에만 집중할 수 있는 환경 구축.

### 2. 향후 계획

* Jira, GitHub, GitLab 등 다양한 협업 도구 간의 API 연동을 통해 프로젝트 매니지먼트 자동화 범위를 확대할 예정입니다.

---

## 💡 Reflection

> 프로젝트 기획 단계에서 AI 모델의 구현 가능성을 기술적으로 검증하는 과정이 매우 뜻깊었습니다. 4주라는 한정된 기간 내에 최상의 퍼포먼스를 내기 위해 **On-device AI**와 **WebRTC**를 결합하는 방향성을 확립했으며, 자동화 툴 구축을 통해 개발 생산성을 높이는 경험을 했습니다.

---


## 🧠 Human Emotion Recognition AI Model

실시간 화상 서비스 내에서 사용자의 표정을 분석하여 감정 상태를 피드백하기 위한 AI 모델 개발 프로젝트입니다. 
**AIHub의 고품질 데이터셋**과 **ResNet50 아키텍처**를 활용하여 전처리부터 학습까지 진행하였습니다.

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