# VODA Frontend

VODA 프로젝트의 프론트엔드 모노레포입니다.

## 프로젝트 구조

```
FE/
├── Kiosk/          # 키오스크 앱 (고객용)
└── Owner/          # 점주 관리앱
```

| 앱 | 설명 | 포트 |
|----|------|------|
| Kiosk | 무인 매장 키오스크 화면 (상품 스캔, 결제, 점주 호출) | 3000 |
| Owner | 점주 관리 대시보드 (실시간 모니터링, 알림, 녹화 조회) | 3001 |

## 기술 스택

| 분류 | 기술 | 버전 |
|------|------|------|
| Framework | React | 19.2.3 |
| Build Tool | Vite | 7.2.4 |
| 상태 관리 | Zustand | 5.x |
| 서버 상태 | TanStack Query | 5.x |
| 라우팅 | React Router | 7.x |
| HTTP | Axios | 1.x |
| WebSocket | STOMP.js | 7.2.1 |
| 화상통신 | OpenVidu Browser | 2.32.1 |

## 빠른 시작

### Kiosk 앱

```bash
cd Kiosk
npm install
npm run dev
# http://localhost:3000
```

### Owner 앱

```bash
cd Owner
npm install
npm run dev
# http://localhost:3001
```

## 환경 변수

루트의 `.env.example`을 참고하거나, 각 앱 폴더에 `.env` 파일을 생성하세요.

```bash
VITE_API_TARGET=        # 빈 값 (프록시 사용)
VITE_API_URL=/api
VITE_WS_URL=/ws
VITE_STORE_ID=1
VITE_KIOSK_ID=KIOSK_001
```

## 빌드

```bash
# Kiosk 빌드
cd Kiosk && npm run build

# Owner 빌드
cd Owner && npm run build
```

빌드 결과물은 각 폴더의 `dist/` 디렉토리에 생성됩니다.

## Docker 배포

각 앱은 Nginx 기반 Docker 이미지로 빌드됩니다.

```bash
# Kiosk
cd Kiosk
docker build -t voda-kiosk .

# Owner
cd Owner
docker build -t voda-owner .
```

## 상세 문서

- [Kiosk README](Kiosk/README.md)
- [Owner README](Owner/README.md)
