# VODA - 무인 편의점 AI 감시 시스템

> Video Observation & Detection Automation

무인 편의점의 실시간 영상을 AI로 분석하여 절도, 결제 불일치 등 이상 행위를 감지하고 점주에게 즉시 알림을 전송하는 시스템입니다.

## 주요 기능

- **실시간 영상 감시**: OpenVidu 기반 WebRTC 스트리밍
- **AI 이상행위 감지**: 절도(THEFT), 결제 불일치(MISMATCH), 장기 체류(LONGTERM)
- **즉시 알림**: WebSocket 기반 실시간 알림
- **점주-고객 통화**: 양방향 음성 통화
- **녹화 관리**: S3 저장 및 CloudFront 배포

## 기술 스택

| 분류 | 기술 |
|------|------|
| Frontend | React 19, Vite, Zustand, TanStack Query |
| Backend | Spring Boot 3.5, Spring Security, JPA |
| AI | FastAPI, PyTorch, YOLOv8, TSM |
| Database | PostgreSQL 15 |
| Infra | Docker, AWS S3, OpenVidu |

## 프로젝트 구조

```
S14P11E105/
├── BE/                 # Spring Boot 백엔드
├── FE/
│   ├── Kiosk/         # 키오스크 앱 (React)
│   └── Owner/         # 점주 관리앱 (React)
├── AI/                 # AI 분석 서버 (FastAPI)
├── docker-compose.yml  # 전체 서비스 오케스트레이션
└── exec/              # 포팅 매뉴얼
```

## 빠른 시작

### Docker Compose로 실행

```bash
# 환경 변수 설정
cp .env.example .env
# .env 파일 수정

# 전체 서비스 실행
docker-compose up -d
```

### 접속 정보

| 서비스 | URL |
|--------|-----|
| 키오스크 | http://localhost:3000 |
| 점주 앱 | http://localhost:3001 |
| 백엔드 API | http://localhost:8080 |

### 테스트 계정

- 이메일: `test@ssafy.com`
- 비밀번호: `ssafy123!`

## 상세 문서

각 파트별 상세 내용은 하위 폴더의 README를 참고하세요.

| 문서 | 경로 |
|------|------|
| 백엔드 | [BE/README.md](BE/README.md) |
| 프론트엔드 | [FE/README.md](FE/README.md) |
| AI 서버 | [AI/README.md](AI/README.md) |
| 포팅 매뉴얼 | [exec/](exec/) |

## 포팅 매뉴얼

`exec/` 폴더에 배포 및 운영에 필요한 문서가 있습니다.

- [빌드 및 배포 매뉴얼](exec/1_빌드_및_배포_매뉴얼.md)
- [외부 서비스 정보](exec/2_외부_서비스_정보.md)
- [DB 덤프 및 ERD](exec/3_DB_덤프_및_ERD.md)
- [시연 시나리오](exec/4_시연_시나리오.md)

## 팀 E105

SSAFY 14기 공통 프로젝트

| 이름 | 역할 | 담당 |
|------|------|------|
| 임경수 | 팀장 | 총괄, Frontend |
| 김응서 | 팀원 | Backend👑, Frontend, 문서 관리 |
| 박미영 | 팀원 | UI/UX👑, Frontend, 발표 |
| 박서린 | 팀원 | Frontend👑, 영상 제작 |
| 장주윤 | 팀원 | Infra👑, Backend |
| 조현우 | 팀원 | AI👑, Backend |
