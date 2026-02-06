# Kiosk (고객용 앱)

무인 편의점 키오스크 애플리케이션입니다. 고객이 상품을 스캔하고 결제하며, 필요시 점주와 실시간 통화할 수 있습니다.

## 주요 기능

| 기능 | 설명 |
|------|------|
| 상품 스캔 | 바코드 입력으로 상품 조회 및 장바구니 추가 |
| 결제 | 장바구니 상품 결제 처리 |
| 점주 호출 | WebRTC 기반 양방향 음성 통화 |
| 실시간 스트리밍 | OpenVidu 기반 카메라 영상 송출 (AI 분석용) |
| 알림 수신 | WebSocket으로 점주/AI 알림 수신 및 음성 안내 |

## 기술 스택

| 분류 | 기술 | 버전 |
|------|------|------|
| Framework | React | 19.x |
| Build Tool | Vite | 7.x |
| 상태 관리 | Zustand | 5.x |
| 서버 상태 | TanStack Query | 5.x |
| 라우팅 | React Router | 7.x |
| HTTP | Axios | 1.x |
| WebSocket | STOMP.js | 7.x |
| 화상통신 | OpenVidu Browser | 2.32.x |

## 페이지 구조

| 경로 | 페이지 | 설명 |
|------|--------|------|
| `/` | KioskMainPage | 메인 화면 (대기 상태) |
| `/product-scan` | ProductScanPage | 상품 스캔 및 장바구니 |
| `/communication` | CommunicationPage | 점주와 음성 통화 |
| `/payment-complete` | PaymentCompletePage | 결제 완료 안내 |
| `/dev/publisher` | DevPublisherPage | 카메라 스트리밍 등록 (개발용) |

## 폴더 구조 (FSD)

```
src/
├── app/                          # 앱 초기화, 프로바이더, 라우터
│   ├── providers/
│   └── routes/
│
├── pages/                        # 페이지 컴포넌트
│   ├── kiosk-main/               # 메인 화면
│   ├── product-scan/             # 상품 스캔
│   ├── communication/            # 점주 통화
│   ├── payment-complete/         # 결제 완료
│   └── dev-publisher/            # 카메라 등록 (개발용)
│
├── widgets/                      # 독립적인 UI 블록
│   ├── alert-overlay/            # 알림 오버레이
│   └── call-button/              # 점주 호출 버튼
│
├── features/                     # 사용자 액션, 비즈니스 로직
│   ├── appeal/                   # 이의 제기 모달
│   ├── audio-stream/             # 오디오 스트림 (점주 음성 수신)
│   ├── back-confirm/             # 뒤로가기 확인
│   ├── cart-mismatch/            # 장바구니 불일치 알림
│   ├── item-search/              # 상품 검색
│   ├── payment/                  # 결제 처리
│   ├── payment-start/            # 결제 시작 (AI 분석 요청)
│   ├── store/                    # 매장/키오스크 상태
│   ├── video-publish/            # 영상 송출 (OpenVidu)
│   ├── voice-call-bidirectional/ # 양방향 음성 통화
│   └── voice-call-request/       # 통화 요청 (WebSocket)
│
├── entities/                     # 비즈니스 엔티티
│
└── shared/                       # 공용 유틸, UI, API
    ├── api/                      # Axios 클라이언트
    └── ...
```

## 빠른 시작

```bash
# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
# http://localhost:3000
```

## 환경 변수

`.env` 파일을 생성하거나 루트의 `.env.example`을 참고하세요.

```bash
VITE_API_TARGET=        # 빈 값 (Vite 프록시 사용)
VITE_API_URL=/api       # API 경로
VITE_WS_URL=/ws         # WebSocket 경로
VITE_STORE_ID=1         # 매장 ID
VITE_KIOSK_ID=KIOSK_001 # 키오스크 ID
```

## 스크립트

| 명령어 | 설명 |
|--------|------|
| `npm run dev` | 개발 서버 실행 (포트 3000) |
| `npm run build` | 프로덕션 빌드 |
| `npm run preview` | 빌드 결과 미리보기 |
| `npm run lint` | ESLint 검사 |

## 빌드

```bash
npm run build
```

빌드 결과물은 `dist/` 디렉토리에 생성됩니다.

## Docker 배포

```bash
docker build -t voda-kiosk .
docker run -p 3000:80 voda-kiosk
```

## 주요 흐름

### 1. 상품 스캔 → 결제

```
/ (대기) → /product-scan (상품 스캔) → 결제 → /payment-complete
```

### 2. 점주 호출

```
/product-scan → 호출 버튼 → /communication (양방향 통화) → 통화 종료 → /product-scan
```

### 3. 카메라 스트리밍 등록 (시연용)

```
/dev/publisher → 스트리밍 시작 → AI 서버에서 영상 분석
```
