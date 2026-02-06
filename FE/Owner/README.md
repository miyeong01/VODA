# Owner (점주 앱)

무인 편의점 점주용 관리 애플리케이션입니다. 실시간 CCTV 모니터링, AI 이상행위 알림 수신, 고객 통화, 녹화 영상 조회 등을 제공합니다.

## 주요 기능

| 기능 | 설명 |
|------|------|
| 대시보드 | 실시간 CCTV 영상 모니터링 (다중 카메라) |
| 이벤트 타임라인 | AI 감지 이벤트 시간순 조회 |
| 녹화 기록 | 저장된 녹화 영상 목록 및 재생 |
| 실시간 알림 | 절도/불일치/장기체류 이벤트 즉시 알림 |
| 고객 통화 | 키오스크 고객과 양방향 음성 통화 |
| 매장 설정 | AI 민감도, 운영시간, 카메라 관리 |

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
| 날짜 선택 | react-datepicker | 9.x |
| 아이콘 | lucide-react | 0.5x |

## 페이지 구조

| 경로 | 페이지 | 설명 |
|------|--------|------|
| `/login` | Login | 로그인 |
| `/signup` | SignUp | 회원가입 |
| `/dashboard` | DashboardPage | 실시간 CCTV 모니터링 |
| `/timeline` | TimelinePage | 이벤트 타임라인 |
| `/records` | RecordsPage | 녹화 기록 목록 |
| `/records/:videoId` | RecordDetailPage | 녹화 상세 재생 |
| `/settings/general` | SettingsPage | 일반 설정 |
| `/settings/camera` | SettingsPage | 카메라 설정 |
| `/video-viewer/:eventId` | VideoViewerPage | 이벤트 영상 뷰어 |

## 폴더 구조 (FSD)

```
src/
├── app/                          # 앱 초기화, 프로바이더, 라우터
│   ├── providers/
│   │   ├── QueryProvider.jsx     # TanStack Query
│   │   └── RouterProvider.jsx    # React Router
│   └── routes/
│       ├── index.jsx             # 라우트 정의
│       └── ProtectedRoute.jsx    # 인증 가드
│
├── pages/                        # 페이지 컴포넌트
│   ├── login/                    # 로그인
│   ├── signup/                   # 회원가입
│   ├── dashboard/                # 대시보드
│   ├── timeline/                 # 이벤트 타임라인
│   ├── records/                  # 녹화 기록
│   ├── record-detail/            # 녹화 상세
│   ├── settings/                 # 설정
│   └── video-viewer/             # 영상 뷰어
│
├── widgets/                      # 독립적인 UI 블록
│   ├── header/                   # 헤더 (알림, 점포 선택)
│   └── sidebar/                  # 사이드바 (네비게이션)
│
├── features/                     # 사용자 액션, 비즈니스 로직
│   ├── auth/                     # 인증 (로그인, 회원가입, 토큰)
│   ├── store/                    # 매장 CRUD
│   ├── camera/                   # 카메라 관리
│   ├── notification/             # 알림 관리
│   ├── event/                    # 이벤트 조회
│   ├── timeline/                 # 타임라인 조회
│   ├── records/                  # 녹화 기록 조회
│   ├── settings/                 # 설정 관리
│   ├── video-stream/             # 실시간 영상 스트리밍 (OpenVidu)
│   └── voice-call/               # 음성 통화 (WebRTC)
│
├── entities/                     # 비즈니스 엔티티
│
└── shared/                       # 공용 유틸, UI, API
    ├── api/                      # Axios 클라이언트
    ├── ui/                       # 공용 UI 컴포넌트
    └── lib/                      # 유틸 함수, 훅
```

## 빠른 시작

```bash
# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
# http://localhost:3001
```

## 환경 변수

`.env` 파일을 생성하거나 루트의 `.env.example`을 참고하세요.

```bash
VITE_API_TARGET=        # 빈 값 (Vite 프록시 사용)
VITE_API_URL=/api       # API 경로
VITE_WS_URL=/ws         # WebSocket 경로
VITE_STORE_ID=1         # 매장 ID
```

## 스크립트

| 명령어 | 설명 |
|--------|------|
| `npm run dev` | 개발 서버 실행 (포트 3001) |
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
docker build -t voda-owner .
docker run -p 3001:80 voda-owner
```

## 인증 흐름

```
/ → (미인증) → /login → 로그인 성공 → /dashboard
                ↓
            /signup → 가입 성공 → /login
```

- JWT 토큰 기반 인증
- Access Token 만료 시 자동 갱신 (Refresh Token)
- 인증 필요 페이지는 `ProtectedRoute`로 보호

## WebRTC 영상 스트리밍

```jsx
// 사용 예시
import { useVideoStream } from '@/features/video-stream';

const { stream, isConnected } = useVideoStream(cameraId);

<video ref={videoRef} autoPlay />
```

- OpenVidu 기반 WebRTC 스트리밍
- 다중 카메라 동시 연결 지원
- 연결 상태 자동 관리
