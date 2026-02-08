# VODA Backend

> Spring Boot 기반 REST API 서버

## 📁 프로젝트 구조

```
BE/src/main/java/com/ssafy/be/
├── domain/                    # 도메인별 패키지
│   ├── aianalysis/           # AI 분석 세션 관리
│   ├── alarm/                # 알람 조회
│   ├── auth/                 # 인증/인가 (JWT)
│   ├── call/                 # 점주-고객 통화
│   ├── camera/               # 카메라 설정
│   ├── event/                # 이벤트 (절도, 불일치 등)
│   ├── kiosk/                # 키오스크 연동
│   ├── notification/         # 알림 (WebSocket)
│   ├── openvidu/             # OpenVidu 세션/토큰
│   ├── store/                # 매장 관리
│   ├── user/                 # 사용자
│   └── video/                # 영상 관리
└── global/                   # 공통 설정
    ├── config/               # Security, WebSocket, S3 등
    ├── exception/            # 예외 처리
    └── util/                 # 유틸리티
```

## 🔌 주요 API

| 도메인 | 엔드포인트 | 설명 |
|--------|-----------|------|
| Auth | `POST /api/auth/login` | 로그인 |
| Store | `GET /api/stores/{storeId}` | 매장 정보 |
| Event | `GET /api/events` | 이벤트 목록 |
| Video | `GET /api/videos/{videoId}` | 영상 상세 |
| Kiosk | `POST /api/kiosk/analysis/start` | AI 분석 시작 |
| Call | `POST /api/calls/request` | 통화 요청 |
| OpenVidu | `POST /api/openvidu/sessions` | 세션 생성 |

## 📐 코드 컨벤션

### 계층 구조
```
Controller → Service → Repository
     ↓           ↓
   DTO        Entity
```

### 패키지 구조 (도메인별)
```
domain/event/
├── controller/     # REST API
├── service/        # 비즈니스 로직
├── repository/     # JPA Repository
├── entity/         # DB 엔티티
└── dto/            # 요청/응답 DTO
```

### 명명 규칙
- **클래스**: `PascalCase` (EventController)
- **메서드/변수**: `camelCase` (getEventById)
- **상수**: `UPPER_SNAKE_CASE`

## 🧪 테스트

```bash
./gradlew test
```

## 📚 상세 문서

- [빌드 및 배포](../exec/1_빌드_및_배포_매뉴얼.md)
- [환경 변수 설정](../exec/1_빌드_및_배포_매뉴얼.md#3-환경-변수-설정)
- [DB 구조 (ERD)](../exec/3_DB_덤프_및_ERD.md)
