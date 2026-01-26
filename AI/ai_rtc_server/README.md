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

### 헬스 체크

| Method | Path | 설명 |
|--------|------|------|
| `GET` | `/` | 헬스 체크 |
| `GET` | `/health` | 상세 헬스 체크 (설정 포함) |

### OpenVidu 세션 관리

| Method | Path | 설명 |
|--------|------|------|
| `POST` | `/openvidu/join-session` | 세션 참가 |
| `POST` | `/openvidu/leave-session/{session_id}` | 세션 종료 |
| `GET` | `/openvidu/active-sessions` | 활성 세션 목록 |
| `GET` | `/openvidu/session/{session_id}/streams` | 세션 스트림 목록 |

### Spring 백엔드 호환 API (AiServerService에서 호출)

| Method | Path | 설명 |
|--------|------|------|
| `POST` | `/analysis/start` | 분석 시작 (세션 연결) |
| `POST` | `/analysis/stop/{session_id}` | 분석 종료 |
| `GET` | `/analysis/status` | 분석 상태 조회 |
| `POST` | `/kiosk/analyze` | 상품 인식 (KIOSK 카메라) |
| `GET` | `/kiosk/status/{session_id}` | KIOSK 상태 조회 |
| `POST` | `/video/record` | 영상 녹화 시작/종료 (MAIN_HALL) |
| `GET` | `/video/status/{session_id}` | 녹화 상태 조회 |
| `GET` | `/video/list` | 활성 녹화 목록 |

### 디버그/테스트 API

| Method | Path | 설명 |
|--------|------|------|
| `GET` | `/debug/stats` | 모든 세션 프레임 통계 |
| `GET` | `/debug/stats/{session_id}` | 특정 세션 통계 |
| `GET` | `/debug/last-frame/{session_id}` | 최근 수신 프레임 정보 |
| `POST` | `/debug/capture/{session_id}` | 현재 프레임 캡처 |
| `GET` | `/debug/monitor/{session_id}` | 실시간 모니터링 (터미널 로그) |
| `GET` | `/debug/connection-test` | 연결 상태 테스트 |
| `GET` | `/debug/help` | 디버그 API 도움말 |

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

## 영상 수신 테스트 방법

### 전제 조건

1. Spring 백엔드 서버 실행 중 (토큰 발급용)
2. OpenVidu 서버 실행 중

### 테스트 순서

```bash
# 터미널 1: AI 서버 실행
cd AI/ai_rtc_server
pip install -r requirements.txt
python main.py

# 서버 시작 시 다음과 같은 안내가 출력됩니다:
# ======================================================================
#   VODA AI RTC Server 시작
# ======================================================================
#   OpenVidu URL  : https://www.voidaa.shop
#   Backend URL   : http://43.203.240.171:8080
# ======================================================================
#
# 📹 영상 수신 테스트 방법:
# ----------------------------------------------------------------------
#   1. FE에서 http://localhost:3000/dev/publisher 접속
#   2. 세션 ID 확인 (기본값: store_105)
#   3. '카메라 시작' → '송출 시작' 클릭
#   4. 아래 명령으로 AI 서버에 연결 요청:
#
#      curl -X POST http://localhost:8000/analysis/start \
#        -H "Content-Type: application/json" \
#        -d '{"sessionId": "store_105", "cameras": ["KIOSK"]}'
#
#   5. 이 터미널에서 프레임 수신 로그 확인
# ----------------------------------------------------------------------
```

```bash
# 터미널 2: FE 키오스크 실행
cd FE/Kiosk
npm install
npm run dev
```

```
# 브라우저에서
1. http://localhost:3000/dev/publisher 접속
2. 세션 ID 확인 (기본값: store_105)
3. '카메라 시작' 클릭
4. '송출 시작' 클릭
```

```bash
# 터미널 3: AI 서버에 분석 시작 요청
curl -X POST http://localhost:8000/analysis/start \
  -H "Content-Type: application/json" \
  -d '{"sessionId": "store_105", "cameras": ["KIOSK"]}'
```

### 터미널 1 출력 예시 (영상 수신 성공 시)

```
======================================================================
🎥 비디오 트랙 연결됨!
======================================================================
  세션 ID   : store_105
  스트림 ID : str_xxx
======================================================================

----------------------------------------------------------------------
📊 프레임 상세 정보 (첫 프레임 기준)
----------------------------------------------------------------------
  해상도       : 640 x 480 pixels
  픽셀 포맷    : yuv420p
  타임베이스   : 1/90000
  PTS          : 12345
----------------------------------------------------------------------

======================================================================
🎬 첫 프레임 수신!
======================================================================
  세션 ID    : store_105
  해상도     : 640 x 480 pixels
  포맷       : bgr24 (numpy: uint8, 3ch)
  수신 시각  : 14:30:25.123
======================================================================

프레임 수신 중... (30프레임마다 상태 출력)

[14:30:26] Frame #   30 | FPS:  29.8 | Size: 640x480 | Total: 30 | Time: 1.0s
[14:30:27] Frame #   60 | FPS:  30.1 | Size: 640x480 | Total: 60 | Time: 2.0s
[14:30:28] Frame #   90 | FPS:  29.9 | Size: 640x480 | Total: 90 | Time: 3.0s
...
```

### API로 상태 확인

```bash
# 수신 상태 확인
curl http://localhost:8000/debug/status/store_105

# 응답:
{
  "sessionId": "store_105",
  "totalFrames": 450,
  "currentFps": 29.8,
  "elapsedSeconds": 15.2,
  "resolution": "640x480",
  "format": "bgr24 (numpy: uint8, 3ch)",
  "isReceiving": true
}
```

### Swagger UI

브라우저에서 `http://localhost:8000/docs` 접속

---

## 영상 데이터 흐름

### 영상이 어떻게 들어오는가?

```
FE Publisher (브라우저)
    │
    │ WebRTC (openvidu-browser)
    ▼
OpenVidu 서버 (미디어 서버)
    │
    │ WebRTC (aiortc)
    ▼
AI RTC Server (Python)
    │
    └── app/services/openvidu_client.py
        │
        ├── 1. WebSocket 연결 (JSON-RPC 시그널링)
        │       wss://openvidu-server/openvidu
        │
        ├── 2. joinRoom → 세션 참가
        │
        ├── 3. receiveVideoFrom → 스트림 구독
        │
        └── 4. RTCPeerConnection.on("track")
                │
                └── track.recv() → VideoFrame 객체
                        │
                        ├── frame.to_ndarray("bgr24")
                        │   → numpy 배열 (height, width, 3)
                        │   → dtype: uint8
                        │   → OpenCV 호환 BGR 형식
                        │
                        └── 콜백 호출
                            ├── debug_router: 터미널 출력
                            ├── analysis_router: 프레임 저장
                            └── frame_sampler: AI 분석
```

### 프레임 데이터 형식

```python
# 1. VideoFrame 객체 (aiortc에서 제공)
frame = await track.recv()

# 프레임 메타데이터
print(f"해상도: {frame.width}x{frame.height}")  # 640x480
print(f"포맷: {frame.format.name}")              # yuv420p
print(f"PTS: {frame.pts}")                       # 타임스탬프

# 2. numpy 배열로 변환
img = frame.to_ndarray(format="bgr24")

# 배열 정보
print(f"shape: {img.shape}")    # (480, 640, 3)
print(f"dtype: {img.dtype}")    # uint8
print(f"size: {img.nbytes}")    # 921600 bytes (640*480*3)

# 3. OpenCV에서 직접 사용 가능
import cv2
cv2.imshow("Frame", img)
cv2.imwrite("frame.jpg", img)
```

### FE Publisher 설정 (참고)

```javascript
// FE/Kiosk/src/features/video-publish/lib/openviduPublisher.js
const publisher = await OV.initPublisherAsync(undefined, {
    audioSource: false,      // 오디오 없음
    videoSource: videoSource,
    publishAudio: false,
    publishVideo: true,
    resolution: '640x480',   // 해상도
    frameRate: 30,           // 프레임레이트
    mirror: false,
});
```

따라서 AI 서버에서 수신하는 영상:
- **해상도**: 640x480
- **FPS**: 30fps
- **포맷**: YUV420P → BGR24 (numpy array)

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

---

## Spring 백엔드 연동

### Spring에서 AI 서버 호출

```java
// AiServerService.java

// 1. 분석 시작
public void startAnalysis(Store store, List<Camera> cameras) {
    String apiUrl = aiServerUrl + "/analysis/start";

    AiAnalysisStartRequest requestDto = AiAnalysisStartRequest.builder()
        .sessionId(store.getSessionId())
        .cameras(cameras.stream()
            .map(camera -> camera.getRole().name())
            .collect(Collectors.toList()))
        .build();

    restTemplate.postForObject(apiUrl, requestEntity, String.class);
}

// 2. 상품 인식
public AiProductAnalysisResponse analyzeProducts(String sessionId) {
    String apiUrl = aiServerUrl + "/kiosk/analyze";

    AiProductAnalysisRequest requestDto = AiProductAnalysisRequest.builder()
        .sessionId(sessionId)
        .cameraRole("KIOSK")
        .build();

    return restTemplate.postForObject(apiUrl, requestEntity, AiProductAnalysisResponse.class);
}

// 3. 영상 녹화 시작
public void startVideoRecording(String sessionId) {
    String apiUrl = aiServerUrl + "/video/record";

    AiVideoRecordRequest requestDto = AiVideoRecordRequest.builder()
        .sessionId(sessionId)
        .cameraRole("MAIN_HALL")
        .action("start")
        .build();

    restTemplate.postForObject(apiUrl, requestEntity, String.class);
}

// 4. 영상 녹화 종료
public String stopVideoRecording(String sessionId) {
    String apiUrl = aiServerUrl + "/video/record";

    AiVideoRecordRequest requestDto = AiVideoRecordRequest.builder()
        .sessionId(sessionId)
        .cameraRole("MAIN_HALL")
        .action("stop")
        .build();

    AiVideoRecordResponse response = restTemplate.postForObject(
        apiUrl, requestEntity, AiVideoRecordResponse.class);
    return response.getClipUrl();
}
```

### API 요청/응답 형식

```json
// POST /analysis/start
// 요청
{
    "sessionId": "ses_ABC123",
    "cameras": ["KIOSK", "MAIN_HALL"]
}
// 응답
{
    "status": "success",
    "message": "세션 ses_ABC123 분석이 시작되었습니다",
    "sessionId": "ses_ABC123",
    "connectedCameras": ["KIOSK", "MAIN_HALL"]
}

// POST /kiosk/analyze
// 요청
{
    "sessionId": "ses_ABC123",
    "cameraRole": "KIOSK"
}
// 응답
{
    "sessionId": "ses_ABC123",
    "items": [
        {"barcode": "8801234567890", "name": "상품A", "count": 2, "confidence": 0.95},
        {"barcode": "8809876543210", "name": "상품B", "count": 1, "confidence": 0.88}
    ],
    "message": "2개 상품 탐지됨",
    "capturedAt": "2024-01-15T10:30:00"
}

// POST /video/record (start)
// 요청
{
    "sessionId": "ses_ABC123",
    "cameraRole": "MAIN_HALL",
    "action": "start"
}
// 응답
{
    "status": "success",
    "message": "세션 ses_ABC123 녹화가 시작되었습니다",
    "sessionId": "ses_ABC123"
}

// POST /video/record (stop)
// 요청
{
    "sessionId": "ses_ABC123",
    "cameraRole": "MAIN_HALL",
    "action": "stop"
}
// 응답
{
    "status": "success",
    "message": "세션 ses_ABC123 녹화가 종료되었습니다",
    "sessionId": "ses_ABC123",
    "clipUrl": "/recordings/ses_ABC123_20240115_103000_abc123.mp4",
    "duration": 120.5
}
```
