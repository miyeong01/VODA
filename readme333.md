# 👁️ VODA (Video Observation & Detection Automation)
### AI 기반 무인 매장 이상행동 탐지 및 실시간 소통 솔루션

![Generic badge](https://img.shields.io/badge/SSAFY-14th-blue.svg) 
![Generic badge](https://img.shields.io/badge/Spring%20Boot-3.5-green.svg) 
![Generic badge](https://img.shields.io/badge/React-19-blue.svg) 
![Generic badge](https://img.shields.io/badge/FastAPI-0.95-teal.svg)

> **"보이지 않는 곳을 보다, 오해를 넘어 소통으로."**
> VODA는 무인 매장의 상품 인식 및 절도 예방뿐만 아니라, **점주와 고객 간의 실시간 소통**을 통해 신뢰를 회복하는 올인원 관리 솔루션입니다.

---

## 📅 프로젝트 소개

### 1. 기획 배경
무인 매장이 급증하면서 절도 범죄 또한 늘어나고 있습니다. 하지만 더 큰 문제는 **점주의 오해로 인해 선량한 고객이 의심받거나, 억울하게 얼굴이 공개되는 사례**입니다. 
VODA는 단순한 감시를 넘어, **AI가 상품과 이상 행동을 정밀하게 포착하면 점주와 고객을 화상으로 연결**하여 즉각적인 상황 파악과 대화를 가능하게 함으로써 신뢰받는 무인 매장 환경을 만듭니다.

### 2. 주요 기능
| 구분 | 기능 | 설명 |
|:---:|:---|:---|
| **AI 분석** | **실시간 상품 인식** | **YOLOv8n** 모델을 활용하여 매장 내 진열된 상품의 종류와 위치를 실시간으로 정확하게 탐지하고 식별합니다. |
| | **이상행동 탐지** | CCTV 영상을 분석하여 **절도(THEFT), 결제 불일치(MISMATCH), 장기 체류(LONGTERM)** 등 의심스러운 행동을 자동 감지합니다. |
| **소통** | **실시간 화상 통화** | 이상 행동 감지 시 점주에게 알림이 가며, **WebRTC 기반 양방향 소통**을 통해 고객과 대화할 수 있습니다. |
| **관리** | **실시간 모니터링** | 점주는 모바일/웹을 통해 매장 상황을 실시간으로 확인하고 제어할 수 있습니다. |
| **보안** | **녹화 및 증거 확보** | 감지된 이상 행동 시점의 영상(움짤/클립)을 클라우드에 자동 저장하여 증거 자료로 활용합니다. |

---

## 📸 프로젝트 시연 (Preview)

> *이곳에 프로젝트 시연 GIF나 스크린샷을 배치하세요.*

| 상품 인식 및 이상행동 탐지 | 실시간 화상 소통 | 점주 관리자 화면 |
|:---:|:---:|:---:|
| (상품 인식 및 탐지 GIF) | (화상 통화 연결 GIF) | (관리자 앱 GIF) |

---

## 🛠 기술 스택 (Tech Stack)

### Architecture
![System Architecture](https://via.placeholder.com/800x400?text=System+Architecture+Diagram)

### Detail
| 분류 | 기술 스택 | 비고 |
|:---:|:---|:---|
| **Frontend** | React 19, Vite, Zustand, TanStack Query | Owner App / Kiosk App |
| **Backend** | Spring Boot 3.5, Spring Security, JPA | REST API Server |
| **AI** | FastAPI, PyTorch, **YOLOv8 (Object Detection)**, TSM (Action Recognition) | 상품 인식 및 행동 분석 |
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






기존에 작성해주신 `README.md` 파일의 기술적인 상세 내용(버전, 포트, 실행 방법)과 앞서 말씀해주신 프로젝트의 기획 의도(오해 해소, 소통)를 완벽하게 결합하여 재구성했습니다.

이 내용을 그대로 `README.md`에 복사하여 사용하시면 됩니다.

---

### 📝 VODA 프로젝트 README.md 추천안

```markdown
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

```
---

## 👥 Team VODA (E105)

**SSAFY 14기 공통 프로젝트 E105팀**

| 이름 | 역할 | 담당 업무 |
| --- | --- | --- |
| **임경수** | 👑 팀장 | 프로젝트 총괄, Frontend (UI/UX) |
| **김응서** | 👑 Backend | Backend Core, Frontend, 문서 관리 |
| **박미영** | 👑 Frontend | UI/UX 디자인, Frontend 개발, 발표 |
| **박서린** | 👑 Frontend | Frontend 개발, YoloV8n 학습, UCC/영상 제작 |
| **장주윤** | 👑 Infra | Infra 구축 (AWS/Docker), Backend 지원 |
| **조현우** | 👑 AI | TSM 모델 학습, 데이터 파이프라인 구축 |

