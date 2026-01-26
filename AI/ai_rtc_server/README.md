# VODA AI RTC Server

OpenVidu 세션에 연결하여 실시간 영상 스트림을 수신하고, AI 분석 파이프라인으로 전달하는 서버입니다.

---

## 전체 아키텍처

```
┌─────────────┐         ┌─────────────┐
│   Kiosk     │         │    Owner    │
│  (카메라)   │         │ (대시보드)  │
└──────┬──────┘         └──────┬──────┘
       │ publish                │ subscribe
       ▼                        ▼
┌─────────────────────────────────────┐
│         OpenVidu 서버               │
│    (WebRTC 미디어 서버)             │
└──────────────────┬──────────────────┘
                   │ subscribe (AI 서버)
                   ▼
┌─────────────────────────────────────┐
│       AI RTC Server (이 프로젝트)    │
│                                     │
│  1. WebSocket으로 세션 참가         │
│  2. 영상 스트림 수신 (30fps)        │
│  3. 프레임 샘플링 (→ 1fps)          │
│  4. AI 분석 (담당자 구현 예정)       │
│  5. 이상 감지 시 백엔드로 알림       │
└──────────────────┬──────────────────┘
                   │ POST /events
                   ▼
┌─────────────────────────────────────┐
│       Spring Boot 백엔드            │
│                                     │
│  - Event/Alarm 저장                 │
│  - WebSocket으로 프론트 알림         │
└─────────────────────────────────────┘
```

---

## 폴더 구조

```
ai-rtc-server/
│
├── main.py                 # 서버 진입점 (FastAPI 앱)
├── requirements.txt        # Python 의존성 (pip용)
├── Dockerfile              # Docker 빌드 설정
├── docker-compose.yml      # 로컬 테스트용 Docker Compose
├── .env.example            # 환경 변수 예시
├── .dockerignore           # Docker 빌드 제외 파일
│
└── app/
    │
    ├── api/                        # API 엔드포인트 (라우터)
    │   ├── rtc_router.py           # 기본 WebRTC 테스트용 (레거시)
    │   └── openvidu_router.py      # OpenVidu 세션 연동 (핵심)
    │
    ├── services/                   # 비즈니스 로직
    │   ├── openvidu_service.py     # 백엔드에서 토큰 발급
    │   ├── openvidu_client.py      # OpenVidu WebSocket 시그널링 (핵심)
    │   ├── frame_sampler.py        # 프레임 샘플링 + 전처리
    │   └── alert_service.py        # 백엔드로 알림 전송
    │
    ├── models/                     # 데이터 모델
    │   └── detection.py            # AI 탐지 결과 모델
    │
    └── core/                       # 설정
        └── config.py               # 환경 변수 관리 (Pydantic)
```

---

## 각 파일 역할

### 진입점

| 파일 | 역할 |
|------|------|
| `main.py` | FastAPI 앱 생성, 라우터 등록, CORS 설정, 헬스체크 |

### API 라우터 (`app/api/`)

| 파일 | 역할 |
|------|------|
| `openvidu_router.py` | `/openvidu/*` 엔드포인트 - 세션 참가/종료/조회 |
| `rtc_router.py` | `/rtc/*` 엔드포인트 - 기본 WebRTC 테스트용 (참고용) |

### 서비스 (`app/services/`)

| 파일 | 역할 |
|------|------|
| `openvidu_client.py` | **핵심** - OpenVidu WebSocket 연결, JSON-RPC 시그널링, 스트림 구독 |
| `openvidu_service.py` | Spring Boot 백엔드에서 OpenVidu 토큰 발급 |
| `frame_sampler.py` | N프레임마다 1개 추출, OpenCV 리사이즈/RGB 변환 |
| `alert_service.py` | 탐지 결과를 백엔드 API로 전송 (쿨다운, 재시도 포함) |

### 모델 (`app/models/`)

| 파일 | 역할 |
|------|------|
| `detection.py` | `DetectionResult`, `EventCategory` 등 데이터 클래스 정의 |

### 설정 (`app/core/`)

| 파일 | 역할 |
|------|------|
| `config.py` | 환경 변수 로드 (Pydantic Settings 기반) |

---

## 주요 흐름

### 1. 세션 참가 흐름

```
클라이언트 → POST /openvidu/join-session {"session_id": "xxx"}
    │
    ├─ 1. 백엔드 API 호출하여 토큰 발급
    ├─ 2. OpenVidu WebSocket 연결 (wss://openvidu-server/openvidu)
    ├─ 3. joinRoom 메시지 전송
    ├─ 4. 기존 참가자의 스트림 자동 구독
    └─ 5. 프레임 수신 시작
```

### 2. 프레임 처리 흐름

```
OpenVidu에서 프레임 수신 (30fps)
    │
    ▼
FrameSampler (30프레임마다 1개 통과 → 1fps)
    │
    ▼
전처리 (리사이즈 640x480, RGB 변환)
    │
    ▼
AI Detector 콜백 호출 (AI 담당자가 구현)
    │
    ▼ (이상 감지 시)
AlertService → 백엔드 POST /events
```

---

## API 엔드포인트

| Method | Path | 설명 |
|--------|------|------|
| `GET` | `/` | 헬스 체크 |
| `GET` | `/health` | 상세 헬스 체크 (설정 포함) |
| `POST` | `/openvidu/join-session` | 세션 참가 |
| `POST` | `/openvidu/leave-session/{session_id}` | 세션 종료 |
| `GET` | `/openvidu/active-sessions` | 활성 세션 목록 |
| `GET` | `/openvidu/session/{session_id}/streams` | 세션 스트림 목록 |

---

## 환경 변수 (.env)

| 변수 | 설명 | 기본값 |
|------|------|--------|
| `OPENVIDU_URL` | OpenVidu 서버 주소 | `https://www.voidaa.shop` |
| `OPENVIDU_SECRET` | OpenVidu 시크릿 | - |
| `BACKEND_URL` | Spring Boot 백엔드 주소 | `http://43.203.240.171:8080` |
| `SAMPLE_EVERY_N_FRAMES` | 샘플링 간격 | `30` |
| `TARGET_FRAME_WIDTH` | 출력 프레임 너비 | `640` |
| `TARGET_FRAME_HEIGHT` | 출력 프레임 높이 | `480` |
| `ALERT_COOLDOWN_SECONDS` | 알림 쿨다운 | `10` |

---

## 실행 방법

### 로컬 실행

```bash
# 1. 환경 변수 설정
cp .env.example .env
# .env 파일 편집

# 2. 의존성 설치
pip install -r requirements.txt

# 3. 서버 실행
uvicorn main:app --reload --port 8000
```

### Docker 실행

```bash
# 빌드 및 실행
docker build -t voda-ai-server .
docker run -p 8000:8000 --env-file .env voda-ai-server

# 또는 docker-compose
docker-compose up -d
```

---

## AI 담당자 작업 가이드

AI 탐지 로직은 `app/services/detector.py` 파일을 생성하여 구현합니다.

### 구현해야 할 것

1. **`detector.py` 파일 생성** - YOLO 등 모델 로드 및 탐지 로직
2. **`register_detector()` 호출** - 프레임 콜백 등록
3. **`send_alert()` 호출** - 이상 감지 시 알림 전송

### 제공되는 인터페이스

- `SampledFrame` - 샘플링된 프레임 데이터 (image, session_id, stream_id 등)
- `DetectionResult` - 탐지 결과 모델 (category, confidence, ai_message 등)
- `EventCategory` - 이벤트 종류 (THEFT, MISMATCH, LONGTERM, NORMAL)
- `send_alert()` - 백엔드로 알림 전송하는 함수

### 참고 파일

- [frame_sampler.py](app/services/frame_sampler.py) - `SampledFrame` 클래스 정의
- [detection.py](app/models/detection.py) - `DetectionResult`, `EventCategory` 정의
- [alert_service.py](app/services/alert_service.py) - `send_alert()` 함수
- [openvidu_router.py](app/api/openvidu_router.py) - `register_detector()` 함수

---

## 기술 스택

- **Python 3.10**
- **FastAPI** - 웹 프레임워크
- **aiortc** - Python WebRTC 구현
- **websockets** - OpenVidu 시그널링
- **OpenCV** - 프레임 전처리
- **httpx** - 비동기 HTTP 클라이언트
- **Pydantic** - 데이터 검증 및 설정 관리
