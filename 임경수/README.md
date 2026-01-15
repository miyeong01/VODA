# 2026-01-16 과제
##  E105_임경수

[연습 GitHub](https://github.com/imgyeongsu/common-test/tree/test)
# 개요
클로드와 함께 프로젝트 생성을 실습 함으로써 다음 개념을 학습하며 각 기술스택을 최대한 이해하려 노력하였습니다.

## 📂 폴더 구조
```
임경수/
├── 01_React/              # React 프로젝트 전체
├── 02_WebRTC/             # WebRTC 학습 가이드
├── 03_Signaling_Server/   # Signaling 서버
├── 04_Docker/             # Docker 배포 설정
└── README.md              # 프로젝트 개요 (현재 파일)
```

# 1. React
React 19.2.0 기반 SPA(Single Page Application) 프로젝트를 구축하였습니다.

## 프로젝트 아키텍처
**Pure Feature-based Architecture**를 채택하여 확장 가능하고 유지보수하기 쉬운 구조로 설계하였습니다.

### 디렉토리 구조
```
src/
├── app/                    # 앱 진입점 (라우팅, 전역 상태)
├── pages/                  # 라우트 페이지 (Feature 조합)
│   ├── IntroPage.jsx
│   ├── MediaCapturePage.jsx
│   └── PeerConnectionPage.jsx
├── features/               # 독립적인 비즈니스 기능 단위
│   └── webrtc-learning/
│       ├── components/     # UI 컴포넌트
│       ├── hooks/          # 커스텀 훅
│       ├── api/            # API 요청
│       └── types/          # 타입 정의
└── shared/                 # 공용 요소 (디자인 시스템, 유틸리티)
```

### 핵심 개발 원칙
1. **자기 완결성**: 각 Feature는 독립적으로 완결된 기능 단위
2. **엄격한 캡슐화**: `index.js`를 통한 Public API만 노출
3. **수평 참조 금지**: Features 간 직접 참조 불가

자세한 내용은 [ARCHITECTURE.md](01_React/ARCHITECTURE.md)를 참고하세요.

**📁 프로젝트 위치**: [01_React/](01_React/)

# 2. WebRTC
WebRTC (Web Real-Time Communication)를 활용한 P2P 실시간 통신 기능을 학습하고 구현하였습니다.

## 구현 내용
- **LocalMediaCapture**: 로컬 미디어(카메라/마이크) 캡처 기능
- **LocalPeerConnection**: 동일 페이지 내 P2P 연결 테스트

## WebRTC 핵심 개념
- **getUserMedia()**: 카메라/마이크 접근
- **RTCPeerConnection**: P2P 연결 관리
- **SDP (Session Description Protocol)**: 미디어 세션 정보 교환
- **ICE (Interactive Connectivity Establishment)**: NAT 통과 프레임워크
- **STUN/TURN 서버**: 네트워크 제약 환경에서의 연결 지원

## Signaling 프로세스
```
[Peer A] --Offer--> [Signaling Server] --Offer--> [Peer B]
[Peer A] <-Answer-- [Signaling Server] <-Answer-- [Peer B]
[Peer A] <======== P2P Connection ========> [Peer B]
```

자세한 내용은 [WEBRTC_GUIDE.md](02_WebRTC/WEBRTC_GUIDE.md)를 참고하세요.

**📁 가이드 위치**: [02_WebRTC/](02_WebRTC/)

# 3. signaling-server
WebRTC P2P 연결을 위한 Signaling 서버를 Node.js로 구축하여 테스트 하였습니다.

## 주요 기능
- WebSocket 기반 실시간 통신

## 실행 방법
```bash
cd 03_Signaling_Server/signaling-server
npm install
npm start         # 프로덕션 모드
npm run dev       # 개발 모드 (nodemon)
```

서버는 기본적으로 8080 포트에서 실행됩니다.

**📁 서버 위치**: [03_Signaling_Server/](03_Signaling_Server/)

# 4. Docker
컨테이너 기반 애플리케이션 배포를 위한 Docker 설정을 구성하였습니다.

## Docker 구성
- **Frontend Dockerfile**: Nginx 기반 React 앱 배포
- **Signaling Server Dockerfile**: Node.js 서버 컨테이너화
- **docker-compose.yml**: 멀티 컨테이너 통합 관리

## 환경별 설정
- `.env.development`: 로컬 개발 환경 (`localhost:8080`)
- `.env.production`: 프로덕션 환경 (EC2 탄력 IP 또는 도메인)

## Docker 빌드 예시
```bash
# Frontend 빌드 (환경변수 주입)
docker build \
  --build-arg VITE_SIGNALING_URL=https://13.125.x.x:8080 \
  --build-arg VITE_WS_URL=wss://13.125.x.x:8080 \
  -t frontend:prod .

# docker-compose로 통합 실행
docker-compose up -d
```

## EC2 배포
AWS EC2에 Docker 기반으로 배포하는 방법을 학습하였습니다:
1. **EC2 인스턴스 설정**: Ubuntu 22.04 LTS, 탄력 IP 할당
2. **보안 그룹**: 포트 80(HTTP), 443(HTTPS), 8080(Signaling) 개방
3. **배포 방식**:
   - Docker Hub를 통한 이미지 배포
   - Git Clone & Build 방식
   - AWS ECR 활용

## Jenkins CI/CD
GitHub Webhook 기반 자동 배포 파이프라인 구축 방법을 학습하였습니다:
```
Git Push → GitHub Webhook → Jenkins → Docker Build → Docker Hub Push → EC2 Deploy
```

자세한 배포 가이드는 [DOCKER_DEPLOYMENT.md](04_Docker/DOCKER_DEPLOYMENT.md)를 참고하세요.

**📁 Docker 설정 위치**: [04_Docker/](04_Docker/)

---

## 프로젝트 실행 방법

### 로컬 개발 환경
```bash
# 1. Frontend 실행
cd 01_React
npm install
npm run dev

# 2. Signaling Server 실행 (별도 터미널)
cd 03_Signaling_Server/signaling-server
npm install
npm start
```

### Docker로 실행
```bash
cd 04_Docker
docker-compose up
```

## 학습 자료
- [프론트 설계 원칙.pdf](01_React/프론트%20설계%20원칙.pdf) - SPA 설계 가이드
- [ARCHITECTURE.md](01_React/ARCHITECTURE.md) - 프로젝트 아키텍처 가이드
- [WEBRTC_GUIDE.md](02_WebRTC/WEBRTC_GUIDE.md) - WebRTC 학습 가이드
- [DOCKER_DEPLOYMENT.md](04_Docker/DOCKER_DEPLOYMENT.md) - Docker 배포 가이드

