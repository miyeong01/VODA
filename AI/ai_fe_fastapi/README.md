# VODA AI Frame Analysis System

OpenVidu 세션의 CCTV 영상을 Headless Browser를 통해 캡처하고 분석하는 시스템입니다.

## 아키텍처

```
[Kiosk FE]                       [AI System]
    │                                 │
    │ WebRTC (publish)                │
    ▼                                 │
[OpenVidu Server] ◄─────────────────┐ │
    │                               │ │
    │ WebRTC (subscribe)            │ │
    ▼                               │ │
┌─────────────────────────────────────┴─┴────────────────┐
│                    AI System                            │
│  ┌─────────────────┐     ┌───────────────────────┐     │
│  │   FastAPI       │     │   React AI Viewer     │     │
│  │                 │     │                       │     │
│  │ POST /analysis/ │────▶│ Selenium Headless    │     │
│  │     start       │     │ Chrome               │     │
│  │                 │     │                       │     │
│  │ WS /ws/frame   │◀────│ OpenVidu Subscribe   │     │
│  │                 │     │ + Frame Capture      │     │
│  │ Frame Buffer   │     │ + WebSocket Send     │     │
│  │ (deque 300)    │     │                       │     │
│  └─────────────────┘     └───────────────────────┘     │
└────────────────────────────────────────────────────────┘
         │
         ▼ (분석 결과)
[Spring Boot Backend]
```

## 데이터 흐름

1. **Spring Boot가 POST /analysis/start 호출** (sessionId, cameras 전달)
2. FastAPI가 OpenVidu API로 토큰 직접 발급
3. Selenium으로 Headless Chrome 실행
4. Chrome이 AI Viewer 페이지 접속
5. AI Viewer가 OpenVidu 세션에 접속하여 스트림 구독
6. 10fps로 프레임 캡처 → Base64 인코딩 → WebSocket 전송
7. FastAPI가 프레임 수신 → OpenCV 이미지 변환 → 버퍼 저장 + 분석

---

## 빠른 시작

### 1. 환경 설정

```bash
cd AI/ai_fe_fastapi/fastapi

# .env 파일에 OpenVidu 시크릿 설정 (필수!)
# OPENVIDU_SECRET=실제_시크릿_값
```

### 2. FastAPI 서버 실행

```bash
cd AI/ai_fe_fastapi/fastapi

# 가상환경 생성
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 서버 실행
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. React AI Viewer 실행

```bash
cd AI/ai_fe_fastapi/fe

# 의존성 설치
npm install

# 포트 3002로 실행
PORT=3002 npm start
```

---

## 테스트 방법 (단계별)

### 방법 1: 가짜 프레임으로 WebSocket 수신 테스트 (권장 - Selenium 불필요)

이 방법은 Selenium이나 OpenVidu 없이 **FastAPI의 프레임 수신 기능만** 테스트합니다.

**터미널 1 - FastAPI 실행:**
```bash
cd AI/ai_fe_fastapi/fastapi
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**터미널 2 - 가짜 프레임 전송:**
```bash
cd AI/ai_fe_fastapi/fastapi
source venv/bin/activate
python test_client.py --mode fake-frames --session-id store_105 --count 100 --fps 10
```

**FastAPI 터미널에서 확인:**
```
INFO - [WebSocket] 연결 수락: client_id=xxx
INFO - [Buffer] 새 버퍼 생성: store_105/KIOSK
INFO - [Frame] 수신: session=store_105, camera=KIOSK, size=640x480, total=30
INFO - [Frame] 수신: session=store_105, camera=KIOSK, size=640x480, total=60
INFO - [Frame] 수신: session=store_105, camera=KIOSK, size=640x480, total=90
...
```

### 방법 2: 전체 시스템 테스트 (Selenium + OpenVidu)

**Step 1: Kiosk FE에서 스트림 송출**

브라우저에서 https://kiosk.vodaa.shop/dev/publisher 접속:
1. **카메라 시작** 클릭
2. **송출 시작** 클릭
3. 화면에 표시된 **Session ID** 기억

**Step 2: Postman으로 분석 시작**

```
POST http://localhost:8000/analysis/start
Content-Type: application/json

{
    "sessionId": "store_105",
    "cameras": ["KIOSK", "MAIN_HALL"]
}
```

> **Note:** Spring Boot와 동일한 API 스펙입니다. token은 FastAPI가 직접 발급받습니다.

**Step 3: FastAPI 터미널에서 로그 확인**

```
INFO - [API] 분석 시작 요청: sessionId=store_105, cameras=['KIOSK', 'MAIN_HALL']
INFO - [Browser] OpenVidu 토큰 발급 중: store_105
INFO - [OpenVidu] 토큰 발급 성공: wss://ov.vodaa.shop...
INFO - [Browser] ChromeDriver 경로: /Users/.../chromedriver
INFO - [Browser] AI Viewer 접속: http://localhost:3002/ai-viewer?sessionId=store_105
INFO - [Browser] 브라우저 시작 완료: store_105
INFO - [WebSocket] 연결 수락: client_id=xxx
INFO - [Frame] 수신: session=store_105, camera=KIOSK, size=640x480, total=30
...
```

**Step 4: 상태 확인**

```
GET http://localhost:8000/analysis/status
```

**Response:**
```json
{
    "activeSessions": ["store_105"],
    "sessionCount": 1,
    "bufferStats": {
        "store_105": {
            "KIOSK": {
                "total_frames": 150,
                "buffer_size": 150,
                "last_frame_time": "2024-01-26T22:30:15.123456"
            }
        }
    }
}
```

---

## API Reference

### POST /analysis/start

분석 시작 (Spring Boot에서 호출하는 API)

**Request:**
```json
{
    "sessionId": "store_105",
    "cameras": ["KIOSK", "MAIN_HALL"]
}
```

**Response:**
```json
{
    "success": true,
    "sessionId": "store_105",
    "message": "Analysis started successfully",
    "viewerUrl": "http://localhost:3002/ai-viewer?...",
    "cameras": ["KIOSK", "MAIN_HALL"]
}
```

### POST /analysis/stop

분석 종료

**Request:**
```json
{
    "sessionId": "store_105"
}
```

### GET /analysis/status

전체 분석 상태 조회

### GET /health

헬스 체크

### WS /ws/frame

프레임 수신 WebSocket

**Expected Message:**
```json
{
    "sessionId": "store_105",
    "cameraRole": "KIOSK",
    "timestamp": 1706284800000,
    "image": "data:image/jpeg;base64,..."
}
```

---

## 환경 변수 (.env)

```bash
# FastAPI Server Config
HOST=0.0.0.0
PORT=8000

# Frontend AI Viewer URL
AI_VIEWER_URL=http://localhost:3002/ai-viewer

# OpenVidu Settings (필수!)
OPENVIDU_URL=https://ov.vodaa.shop
OPENVIDU_SECRET=실제_시크릿_입력

# Spring Boot Backend URL
BACKEND_URL=http://43.203.240.171:8080

# Chrome Driver Options
CHROME_HEADLESS=true
```

---

## Test Client 사용법

```bash
cd AI/ai_fe_fastapi/fastapi
source venv/bin/activate

# API 테스트 (Spring Boot와 동일한 스펙)
python test_client.py --mode api --session-id store_105

# 가짜 프레임 전송 (WebSocket 수신 테스트)
python test_client.py --mode fake-frames --session-id store_105 --count 100 --fps 10

# WebSocket 상태 모니터링
python test_client.py --mode ws-monitor

# 분석 종료
python test_client.py --mode stop --session-id store_105
```

---

## 트러블슈팅

### ChromeDriver 오류

```
[Errno 8] Exec form: '.../THIRD_PARTY_NOTICES.chromedriver'
```

→ ChromeDriver 경로 문제. 코드에서 자동으로 올바른 경로를 찾도록 수정되어 있습니다.

### OpenVidu 토큰 발급 실패

```
[OpenVidu] 토큰 발급 실패: 401
```

→ `.env` 파일에서 `OPENVIDU_SECRET` 값을 확인하세요.

### WebSocket 연결 실패

→ FastAPI 서버가 실행 중인지 확인하세요.
→ AI Viewer (React)가 3002 포트에서 실행 중인지 확인하세요.

---

## RunPod / Docker 배포

### 로컬 Docker 빌드 및 실행

```bash
cd AI/ai_fe_fastapi

# 빌드
docker build -f fastapi/Dockerfile -t voda-ai-server .

# 실행
docker run -p 8000:8000 \
  -e OPENVIDU_URL=https://43.203.240.171 \
  -e OPENVIDU_SECRET=E1055016ssaa \
  -e CHROME_HEADLESS=true \
  voda-ai-server
```

### docker-compose 실행

```bash
cd AI/ai_fe_fastapi

# .env 파일 생성 (프로젝트 루트의 .env 참조)
cp ../../.env .env

# 실행
docker-compose up -d
```

### RunPod 배포

1. **Docker 이미지 빌드 및 Docker Hub 푸시**
```bash
docker build -f fastapi/Dockerfile -t your-dockerhub/voda-ai-server .
docker push your-dockerhub/voda-ai-server
```

2. **RunPod에서 GPU Pod 생성**
   - Docker Image: `your-dockerhub/voda-ai-server`
   - 포트: 8000
   - 환경 변수 설정:
     - `OPENVIDU_URL`
     - `OPENVIDU_SECRET`
     - `BACKEND_URL`
     - `CHROME_HEADLESS=true`

3. **RunPod 특이사항**
   - GUI가 없으므로 반드시 `CHROME_HEADLESS=true`
   - Xvfb (가상 디스플레이) 자동 실행됨
   - React는 빌드되어 `/static`으로 서빙됨

### RunPod에서 AI Viewer URL

RunPod 환경에서는 React가 FastAPI의 static 폴더에서 서빙되므로:
```
AI_VIEWER_URL=http://localhost:8000/static/index.html
```
