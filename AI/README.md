# E105 VODA AI RTC Server

OpenVidu 세션에 연결하여 실시간 영상 스트림을 수신하고 AI 분석을 수행하는 서버입니다.

## 아키텍처

```
[Kiosk/카메라]                    [Owner 대시보드]
      │ WebRTC (publish)                │
      ▼                                 │
[OpenVidu 서버]◄────────────────────────┘ WebRTC (subscribe)
      │
      │ WebRTC (subscribe)
      ▼
[AI RTC Server] ◄── 이 프로젝트
      │
      ├─ 프레임 샘플링 (30fps → 1fps)
      ├─ AI 분석 (YOLO 등) ← AI 담당자 구현
      │
      ▼ 이상 감지 시
[Spring Boot 백엔드]
      │
      ▼ WebSocket
[프론트엔드 실시간 알림]
```

## 폴더 구조

```
ai-rtc-server/
├── main.py                    # FastAPI 서버 엔트리 포인트
├── requirements.txt           # pip 의존성 (Linux/RunPod용)
├── Dockerfile                 # Docker 빌드 설정
├── docker-compose.yml         # 로컬 테스트용
├── .env.example               # 환경 변수 예시
└── app/
    ├── __init__.py
    ├── api/
    │   ├── rtc_router.py          # 기본 WebRTC 테스트용
    │   └── openvidu_router.py     # OpenVidu 세션 연동 (핵심)
    ├── services/
    │   ├── openvidu_service.py    # 토큰 발급
    │   ├── openvidu_client.py     # WebSocket 시그널링 클라이언트
    │   ├── frame_sampler.py       # 프레임 샘플링
    │   └── alert_service.py       # 백엔드 알림 전송
    ├── models/
    │   └── detection.py           # 탐지 결과 데이터 모델
    └── core/
        └── config.py              # 환경 변수 관리
```

## 빠른 시작

### 1. 환경 설정

```bash
cd AI/ai-rtc-server

# 환경 변수 설정
cp .env.example .env
# .env 파일을 편집하여 실제 값 입력
```

### 2. 로컬 실행 (pip)

```bash
# Python 3.10 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 서버 실행
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Docker 실행

```bash
# 이미지 빌드
docker build -t voda-ai-server .

# 컨테이너 실행
docker run -p 8000:8000 --env-file .env voda-ai-server

# 또는 docker-compose 사용
docker-compose up -d
```

## API 엔드포인트

### OpenVidu 세션 연결

```bash
# 세션 참가
POST /openvidu/join-session
Content-Type: application/json
{
  "session_id": "your-session-id"
}

# 세션 종료
POST /openvidu/leave-session/{session_id}

# 활성 세션 조회
GET /openvidu/active-sessions

# 세션 스트림 조회
GET /openvidu/session/{session_id}/streams
```

## 환경 변수

| 변수 | 설명 | 기본값 |
|------|------|--------|
| `OPENVIDU_URL` | OpenVidu 서버 URL | `https://www.voidaa.shop` |
| `OPENVIDU_SECRET` | OpenVidu 시크릿 | - |
| `BACKEND_URL` | Spring Boot 백엔드 URL | `http://43.203.240.171:8080` |
| `SAMPLE_EVERY_N_FRAMES` | N프레임마다 샘플링 | `30` |
| `TARGET_FRAME_WIDTH` | 출력 프레임 너비 | `640` |
| `TARGET_FRAME_HEIGHT` | 출력 프레임 높이 | `480` |
| `MODEL_PATH` | AI 모델 경로 | `models/yolo.pt` |
| `DETECTION_CONFIDENCE_THRESHOLD` | 탐지 신뢰도 임계값 | `0.5` |
| `ALERT_COOLDOWN_SECONDS` | 알림 쿨다운 (초) | `10` |

## AI 담당자 가이드

### 탐지 로직 구현 방법

`app/services/detector.py` 파일을 생성하여 탐지 로직을 구현합니다:

```python
# app/services/detector.py

from app.api.openvidu_router import register_detector
from app.services.frame_sampler import SampledFrame
from app.services.alert_service import send_alert
from app.models.detection import DetectionResult, EventCategory

# YOLO 모델 로드 (예시)
# from ultralytics import YOLO
# model = YOLO("models/yolo.pt")


async def detect_abnormal_behavior(sampled_frame: SampledFrame):
    """
    이상 행동 탐지 콜백

    이 함수는 샘플링된 프레임마다 호출됩니다 (기본: 1fps)
    """
    image = sampled_frame.image  # numpy array (RGB, 640x480)

    # TODO: YOLO 탐지 수행
    # results = model(image)

    # TODO: 이상 행동 판단
    is_abnormal = False  # 실제 탐지 로직으로 대체
    category = EventCategory.NORMAL
    confidence = 0.0

    # 이상 감지 시 알림 전송
    if is_abnormal:
        result = DetectionResult(
            session_id=sampled_frame.session_id,
            stream_id=sampled_frame.stream_id,
            category=category,
            confidence=confidence,
            ai_message="이상 행동 감지됨",
            frame_number=sampled_frame.frame_number
        )
        await send_alert(result, image)


# 서버 시작 시 탐지기 등록
def init_detector():
    register_detector(detect_abnormal_behavior)
```

### main.py에 탐지기 등록

```python
# main.py에 추가
from app.services.detector import init_detector

@app.on_event("startup")
async def startup():
    init_detector()
```

## RunPod 배포 가이드

### GPU Pod 설정

1. RunPod에서 GPU Pod 생성 (RTX 3090/4090 권장)
2. Docker 이미지 업로드 또는 GitHub에서 직접 빌드
3. 환경 변수 설정
4. 포트 8000 노출

### 주의사항

- **UDP 포트**: WebRTC는 UDP를 사용합니다. RunPod 환경에서 UDP 연결이 안 될 경우 TURN 서버 설정이 필요할 수 있습니다.
- **상시 가동**: 영상 스트림 수신을 위해 Serverless가 아닌 **GPU Pod 상시 가동** 방식을 권장합니다.

## 기존 Conda 환경 (로컬 개발용)

Windows Miniforge 환경에서 개발 시:

```bash
# 환경 생성
conda env create -f environment.yml

# 환경 활성화
conda activate webrtc-ai

# 서버 실행
cd ai-rtc-server
uvicorn main:app --reload
```
