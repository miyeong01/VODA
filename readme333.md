# 👁️ VODA (Video Observation & Detection Automation)
### AI 기반 무인 매장 이상행동 탐지 및 실시간 소통 솔루션

![Generic badge](https://img.shields.io/badge/SSAFY-14th-blue.svg)
![Generic badge](https://img.shields.io/badge/Spring%20Boot-3.5-green.svg)
![Generic badge](https://img.shields.io/badge/React-19-blue.svg)
![Generic badge](https://img.shields.io/badge/FastAPI-0.95-teal.svg)

> **“보이지 않는 곳을 보다, 오해를 넘어 소통으로.”**  
> VODA는 무인 매장에서 발생하는 이상행동을 AI로 감지하되,  
> **AI의 판단을 최종 결론으로 두지 않고 고객과 점주를 즉시 연결하는**  
> 실시간 소통 중심의 무인 매장 관리 솔루션입니다.

---

## 📅 프로젝트 소개

### 1. 기획 배경

무인 매장이 확산되면서 절도 예방을 위한 CCTV·AI 도입이 증가하고 있습니다.  
그러나 실제 현장에서 더 큰 문제는 **범죄보다 ‘오해’**입니다.

AI 오탐이나 불완전한 영상 판단으로 인해  
고객은 **의심받았다는 사실조차 모른 채**  
‘절도 의심 고객’으로 낙인찍히는 사례가 반복되고 있습니다.

VODA는 이 문제를 **기술의 정확도 문제가 아닌 구조의 문제**로 바라보았습니다.  
그래서 더 강력한 감시가 아닌,  
**의심이 발생한 순간 멈추고 사람이 판단할 수 있는 소통 구조**를 설계했습니다.

---

## 💡 해결 아이디어

VODA는 AI의 판단을 **최종 결론으로 사용하지 않습니다.**

- AI는 ‘의심 신호’를 감지하는 역할만 수행
- 판단은 **점주와 고객이 직접 소통하며** 내릴 수 있도록 설계
- 감시 중심이 아닌 **신뢰 회복 중심의 무인 매장 운영**을 목표로 합니다

---

## 🧩 서비스 시나리오

VODA의 핵심 기능은 다음 두 가지 축으로 구성됩니다.

### ① 이상행동 감지 및 실시간 소통

무인 매장 환경에서 AI는 모든 행동을 정확히 판단할 수 없습니다.  
VODA는 이상행동이 감지된 순간, **즉각적인 소통 채널**을 제공합니다.

**시나리오 흐름**
- 매장 CCTV 영상이 WebRTC를 통해 실시간 송출
- AI가 절도 의심 행동(주머니 삽입 등)을 감지
- 점주에게 즉시 알림 전송
- 점주와 매장 간 **WebRTC 기반 실시간 음성/화상 소통**
- 최근 영상 리플레이를 함께 확인
- 오탐일 경우 즉각적인 오해 해소

> AI는 의심을 감지하고,  
> 판단은 사람이 직접 내릴 수 있도록 설계되었습니다.

---

### ② AI 기반 결제 교차 검증

무인 매장에서 가장 빈번하게 발생하는 문제는  
고의가 아닌 **단순 실수로 인한 결제 누락**입니다.

VODA는 결제 단계에서 AI를 활용해  
고객이 실수로 절도범이 되는 상황을 사전에 방지합니다.

**시나리오 흐름**
- 키오스크 카메라가 고객이 들고 있는 상품을 실시간 인식
- AI 인식 결과를 결제 화면에 시각적으로 표시
- 실제 결제 내역과 AI 인식 결과를 비교
- 누락된 상품이 있을 경우 결제 전 알림 제공
- 고객이 즉시 수정 후 정상 결제 가능

> 사후 처벌이 아닌,  
> **사전에 실수를 막는 구조**를 지향합니다.

---

## 📸 프로젝트 시연 (Preview)

> *이곳에 프로젝트 시연 GIF 또는 스크린샷을 추가하세요.*

| 이상행동 감지 및 소통 | 결제 교차 검증 | 점주 관리자 화면 |
|:---:|:---:|:---:|
| (시연 GIF) | (시연 GIF) | (대시보드 화면) |

---

## 🛠 기술 스택 (Tech Stack)

### Architecture
![System Architecture](https://via.placeholder.com/800x400?text=System+Architecture+Diagram)

### Detail

| 분류 | 기술 스택 | 비고 |
|:---:|:---|:---|
| **Frontend** | React 19, Vite, Zustand, TanStack Query | Kiosk / Owner App |
| **Backend** | Spring Boot 3.5, Spring Security, JPA | REST API |
| **AI** | FastAPI, PyTorch, YOLOv8, TSM | 상품 인식 / 행동 인식 |
| **Database** | PostgreSQL 15, Redis | Main DB / Cache |
| **Infra** | AWS EC2·S3·CloudFront, Docker, OpenVidu | 배포 / 실시간 스트리밍 |

---

## 🤖 AI 기술 개요

※ 본 README에서는 전체 구현 중 핵심 개념만을 설명합니다.

- **YOLOv8n**
  - 실시간 처리를 위한 경량 객체 탐지
  - 사람 및 상품 영역 인식
- **TSM (Temporal Shift Module)**
  - 다중 프레임 기반 행동 인식
  - 단일 프레임 오탐 감소
- **Voting / Threshold 전략**
  - 다수 추론 결과 기반 판단
  - 신뢰도 기준 충족 시에만 이벤트 발생

---

## 📂 프로젝트 구조

```bash
S14P11E105/
├── BE/                 # Spring Boot Backend Server
├── FE/
│   ├── Kiosk/          # 매장 내 키오스크 React App
│   └── Owner/          # 점주 관리자 React App
├── AI/                 # AI 분석 서버 (FastAPI)
├── docker-compose.yml  # 서비스 오케스트레이션
└── exec/               # 포팅 매뉴얼 및 산출물
