# 👁️ VODA (Video Observation & Detection Automation)
### AI 기반 무인 매장 이상행동 탐지 및 실시간 소통 솔루션

![Generic badge](https://img.shields.io/badge/SSAFY-14th-blue.svg) 
![Generic badge](https://img.shields.io/badge/Spring%20Boot-3.5-green.svg) 
![Generic badge](https://img.shields.io/badge/React-19-blue.svg) 
![Generic badge](https://img.shields.io/badge/FastAPI-0.95-teal.svg)

> **"보이지 않는 곳을 보다, 오해를 넘어 소통으로."**
> VODA는 무인 매장의 절도 예방뿐만 아니라, **점주와 고객 간의 실시간 소통**을 통해 불필요한 오해를 줄이는 올인원 관리 솔루션입니다.

---

## 📅 프로젝트 소개

### 1. 기획 배경
무인 매장이 급증하면서 절도 범죄 또한 늘어나고 있습니다. 하지만 더 큰 문제는 **점주의 오해로 인해 선량한 고객이 의심받거나, 억울하게 얼굴이 공개되는 사례**입니다. 
VODA는 단순한 감시를 넘어, **AI가 이상 행동을 포착하면 점주와 고객을 화상으로 연결**하여 즉각적인 상황 파악과 대화를 가능하게 함으로써 신뢰받는 무인 매장 환경을 만듭니다.

### 2. 주요 기능
| 구분 | 기능 | 설명 |
|:---:|:---|:---|
| **AI 감시** | **이상행동 탐지** | CCTV 영상을 실시간 분석하여 **절도(THEFT), 결제 불일치(MISMATCH), 장기 체류(LONGTERM)** 행동을 자동 감지합니다. |
| **소통** | **실시간 화상 통화** | 이상 행동 감지 시 점주에게 알림이 가며, **WebRTC 기반 양방향 소통**을 통해 고객과 대화할 수 있습니다. |
| **관리** | **실시간 모니터링** | 점주는 모바일/웹을 통해 매장 상황을 실시간으로 확인하고 제어할 수 있습니다. |
| **보안** | **녹화 및 증거 확보** | 감지된 이상 행동 시점의 영상(움짤/클립)을 클라우드에 자동 저장하여 증거 자료로 활용합니다. |

---

## 📸 프로젝트 시연 (Preview)

> *이곳에 프로젝트 시연 GIF나 스크린샷을 배치하세요.*

| AI 이상행동 탐지 | 실시간 화상 소통 | 점주 관리자 화면 |
|:---:|:---:|:---:|
| (GIF 넣는 곳) | (GIF 넣는 곳) | (GIF 넣는 곳) |

---

## 🛠 기술 스택 (Tech Stack)

### Architecture
![System Architecture](https://via.placeholder.com/800x400?text=System+Architecture+Diagram)

### Detail
| 분류 | 기술 스택 | 비고 |
|:---:|:---|:---|
| **Frontend** | React 19, Vite, Zustand, TanStack Query | Owner App / Kiosk App |
| **Backend** | Spring Boot 3.5, Spring Security, JPA | REST API Server |
| **AI** | FastAPI, PyTorch, YOLOv8, TSM | Anomaly Detection |
| **Database** | PostgreSQL 15, Redis | Main DB / Cache |
| **Infra** | AWS (EC2, S3, CloudFront), Docker, OpenVidu | Deployment & Streaming |

---

## 📂 프로젝트 구조

```bash
S14P11E105/
├── BE/                 # Spring Boot Backend Server
├── FE/
│   ├── Kiosk/          # 매장 내 키오스크용 React App
│   └── Owner/          # 점주 관리자용 React App
├── AI/                 # Computer Vision Analysis Server (FastAPI)
├── docker-compose.yml  # 전체 서비스 오케스트레이션
└── exec/               # 포팅 매뉴얼 및 산출물