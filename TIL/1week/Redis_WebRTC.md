# Redis / WebRTC

### Redis

- Key-Value 형태로 데이터를 저장하는 시스템
- 데이터가 기본적으로 RAM(메모리) 에 올라가 있어서 읽기/쓰기 속도가 매우 빠름
- 단순 문자열만 저장하는 게 아니라 자료구조를 지원
    - String, List, Set, Hash, Sorted Set, Stream 등
    

### DB와 차이점

- 메모리 기반(초고속)
- 자주 쓰는 데이터를 빠르게 처리하는 데 최적
- 대신 메모리는 비싸고 영구 저장은 DB만큼 강하지 않음

### Redis를 주로 사용하는 곳

1. **캐시(Cache)**
- 인기글 목록, 메인 페이지 데이터, 추천 결과 등 Redis에 저장해두고 다음 요청은 바로 꺼내서 줌
- DB 부하 감소 + 응답 속도 개선

---

1. **세션 저장소(Session Store)**
- 어떤 서버로 접속해도 세션을 조회 가능하게 함

---

1. **랭킹/리더보드(점수 순위)**
- Sorted Set

---

1. **큐/비동기 작업(간단한 작업 대기열)**
- Redis에 작업을 쌓아두고 워커가 하나씩 꺼내 처리

---

1. **Pub/Sub(실시간 메시지)**
- Redis를 중간 전달자로 써서 메시지 방송(발행/구독) 구조를 만들기도 함

---

### Redis에서 자주 보이는 개념

- TTL(만료시간)
- Eviction(메모리 부족 시 정책)

### WebRTC 흐름

- 미디어/데이터는 WebRTC(P2P)로 직접 전송
- 대신 “서로 연결하기 위한 사전 준비(주소 교환 같은 거)”는 반드시 서버가 도와줘야 함 → Signaling

- 등장인물
    - 브라우저 A
    - 브라우저 B
    - Signaling 서버: SDP/ICE를 전달만 해주는 메신저 역할 (WebSocket/HTTP 등)
    - STUN/TURN 서버: NAT/방화벽 뚫기용
    - STUN : 밖에서 보면 어떤 IP/포트로 보이나 알려줌
    - TURN : P2P가 안 될 때 중계 서버(릴레이)
- 큰 흐름

Signaling으로 연결 정보(SDP, ICE 후보)를 교환 

→ ICE/NAT traversal로 실제 경로 결정 

→ DTLS로 암호화 연결 

→ SRTP로 미디어, SCTP로 데이터 전송

### 단계별 과정

**Step A. (각자) 미디어 캡처**

브라우저 A가 카메라/마이크를 얻어옴

- `getUserMedia()`로 MediaStream 확보
- 이 스트림 트랙을 `RTCPeerConnection`에 붙임

브라우저 B도 똑같이 준비.

**Step B. Offer/Answer (SDP 교환)**

세션 설정 정보를 주고받음 ⇒ SDP(Session Description Protocol)

1. A가 `createOffer()` → `setLocalDescription(offer)`
2. A는 offer(SDP)를 Signaling 서버로 보내서 B에게 전달
3. B는 offer를 받아 `setRemoteDescription(offer)`
4. B가 `createAnswer()` → `setLocalDescription(answer)`
5. B는 answer(SDP)를 Signaling 서버로 보내서 A에게 전달
6. A는 answer를 받아 `setRemoteDescription(answer)`

*이 시점에는 아직 미디어가 막 흐르진 않음

연결을 어떻게 할지 합의만 한 상태

**Step C. ICE Candidate 교환 (경로 찾기)**

실제로 어떤 네트워크 경로로 연결할지 찾는 단계

- 각 브라우저는 STUN 서버를 통해 ICE candidates 수집
- 수집되는 후보들은 `onicecandidate` 이벤트로 튀어나옴
- 그 후보들을 Signaling 서버로 보내서 상대에게 전달
- 상대는 받은 후보를 `addIceCandidate()`로 등록

그리고 둘이 동시에 “이 후보 조합으로 연결해볼까?” 테스트를 돌려서

- P2P 직접 연결 가능하면 그걸로 확정
- 안 되면 TURN 릴레이로 전환

**Step D. 연결 성립 + 보안(암호화)**

ICE가 성공하면 PeerConnection이 연결 상태로 가고 이때부터는

- DTLS로 키 교환/보안 채널 설정
- 미디어는 SRTP로 암호화되어 전송됨
    
    (즉, WebRTC 미디어는 기본적으로 암호화가 강제됨)
    

**Step E. 미디어 수신/출력**

B는 A의 스트림을 `ontrack` 이벤트로 받음 → 비디오 태그에 붙임

A도 똑같이 B의 스트림을 받음

결과: 서로 화면/소리가 나옴 

### 용어 정리

- **SDP (Session Description Protocol)**
    
    통신 규격/능력 정보를 담아 서로 교환하는 문서
    
- **ICE (Interactive Connectivity Establishment)**
    
    STUN/TURN을 활용해서 가능한 접속 경로 후보(ICE candidates)를 모으고 테스트해서 최종 경로를 정함
    
- **NAT Traversal (NAT 트래버설)**
    
    공유기/방화벽 뒤에 있는 두 브라우저가 서로 연결되게 뚫는 기술/과정
    
- **DTLS (Datagram Transport Layer Security)**
    
    WebRTC는 주로 UDP를 쓰는데 그 위에서 암호화/인증(보안)을 해주는 프로토콜
    
- **SRTP (Secure RTP)**
    
    실제 음성/영상 패킷을 실어 나르는 RTP를 암호화/무결성 보호해서 보내는 방식
    
- **SCTP (Stream Control Transmission Protocol)**
    
    DataChanne에 주로 쓰는 전송 프로토콜.