# Code Review Log

> 코드 리뷰 기록 및 판단 근거 문서

---

## 2026-01-27 리뷰

### 📌 이슈 #3: Owner Sidebar 중복 연결 시도 방지

#### 🔍 리뷰 의견

**파일:** `Owner/src/widgets/sidebar/ui/Sidebar.jsx`

**지적 사항:**
> `handleToggleCall` 함수 내에서 `connect` 호출 전에 `isConnected()` 상태를 확인하여 연결되어 있지 않은 경우에만 연결을 시도하도록 수정하면 불필요한 연결 시도를 방지할 수 있습니다.

---

#### ✅ 현재 상태 분석

##### 1. **Sidebar 컴포넌트 로직 (24-40줄)**

컴포넌트 마운트 시 `useEffect`에서 자동 연결:
```
useEffect(() => {
  await connect('kiosk-session-1', 'OWNER')
  ...
}, [connect, disconnect])
```

##### 2. **handleToggleCall 함수 (42-60줄)**

사용자가 "고객 호출" 버튼 클릭 시 수동 연결 시도:
```
if (connectionState === 'idle' || connectionState === 'failed') {
  await connect('kiosk-session-1', 'OWNER')
}
```

---

#### 🛡️ 현재 방어 장치

##### **방어 1단계: Sidebar 컴포넌트**
- `connectionState` 상태를 확인하여 `idle` 또는 `failed` 상태일 때만 연결 시도
- 이미 `connecting` 또는 `connected` 상태면 연결 스킵

##### **방어 2단계: useAudioPublish Hook (내부)**

**파일:** `Owner/src/features/voice-call/hooks/useAudioPublish.js` (22-27줄)

```
const connect = useCallback(async (sessionId, role = 'OWNER') => {
  if (publisherRef.current?.isConnected()) {
    console.log('[useAudioPublish] 이미 연결됨');
    return; // 중복 연결 방지
  }
  ...
}, [...])
```

- `publisherRef.current?.isConnected()` 체크로 이미 연결된 경우 즉시 리턴
- **실제 OpenVidu 연결 시도가 중복으로 발생하지 않음**

---

#### 🎯 판단 근거

##### ✅ **현재 코드는 안전함**
1. **2중 방어 구조**가 있어 중복 연결이 실제로 발생하지 않음
2. **Sidebar의 상태 체크** + **Hook 내부의 연결 체크** = 안전

##### ⚠️ **개선 여지**
현재 Sidebar의 체크 로직:
```
if (connectionState === 'idle' || connectionState === 'failed')
```

더 명확한 로직:
```
if (connectionState !== 'connected' && connectionState !== 'connecting')
```

**이유:**
- 현재는 "연결 안 된 상태"를 나열하는 방식 (화이트리스트)
- 개선안은 "연결된/연결 중" 상태를 제외하는 방식 (블랙리스트)
- 가독성 향상: "연결되지 않았고 연결 중도 아니면" → 명확한 의도 전달

---

#### 📊 비교 분석

| 항목 | 현재 코드 | 리뷰 제안 | 실제 필요성 |
|------|----------|-----------|------------|
| 중복 연결 방지 | ✅ 2중 방어 | `isConnected()` 추가 | ❌ 이미 충분 |
| 가독성 | ⚠️ 보통 | 개선 가능 | ✅ 권장 |
| 안전성 | ✅ 안전 | 동일 | - |

---

#### 🔧 개선 방향 (선택사항)

##### **옵션 1: 상태 체크 로직 개선 (권장)**

**현재:**
```javascript
if (connectionState === 'idle' || connectionState === 'failed') {
  await connect('kiosk-session-1', 'OWNER')
}
```

**개선안:**
```javascript
// 더 명확한 의도 전달
if (connectionState !== 'connected' && connectionState !== 'connecting') {
  await connect('kiosk-session-1', 'OWNER')
}
```

**또는:**
```javascript
// 연결 필요한 상태인지 확인
const needsConnection = ['idle', 'failed'].includes(connectionState);
if (needsConnection) {
  await connect('kiosk-session-1', 'OWNER')
}
```

##### **옵션 2: isConnected() 직접 사용 (과도함)**

```javascript
// Hook 내부에서 이미 체크하므로 불필요
const { isConnected } = useAudioPublish() // 이런 API는 현재 없음
if (!isConnected()) {
  await connect('kiosk-session-1', 'OWNER')
}
```

**문제점:**
- Hook에서 이미 `isConnected()` 체크를 하고 있음
- 컴포넌트에서 또 체크하면 **중복 로직**
- Zustand의 `connectionState`가 이미 이 역할을 함

---

#### 💡 결론

##### **현재 상태:**
- ✅ 중복 연결 방지는 **이미 구현**되어 있음
- ✅ 2중 방어 구조로 **안전**
- ⚠️ 로직의 **가독성**은 개선 여지 있음

##### **권장 조치:**
1. **필수 아님**: 현재 코드도 안전하게 동작
2. **개선 시**: 상태 체크 로직만 더 명확하게 작성 (옵션 1)
3. **주의**: `isConnected()` 직접 호출은 중복이므로 불필요 (옵션 2 ❌)

##### **우선순위:** 낮음 (Low Priority)
- 기능상 문제 없음
- 코드 가독성 개선 목적으로만 고려

---

### 📌 이슈 #4: Sidebar useEffect 의존성 배열로 인한 반복 연결 우려

#### 🔍 리뷰 의견

**파일:** `Owner/src/widgets/sidebar/ui/Sidebar.jsx`

**지적 사항:**
> `useEffect` 의존성 배열에 `[connect, disconnect]`를 넣고 있는데, 이로 인해 의존성이 변경될 때마다 연결/해제가 반복될 수 있습니다. 마운트 시 1회만 연결하고 싶다면 빈 배열 `[]`을 사용하거나, `connectionState`를 확인하여 이미 연결된 경우 재연결하지 않도록 조건을 추가하는 것이 안전합니다.

---

#### ✅ 현재 상태 분석

##### **현재 코드 (24-40줄):**

```
useEffect(() => {
  const initConnection = async () => {
    try {
      await connect('kiosk-session-1', 'OWNER')
      console.log('[Sidebar] OpenVidu 연결 완료')
    } catch (error) {
      console.error('[Sidebar] OpenVidu 연결 실패:', error)
    }
  }

  initConnection()

  return () => {
    disconnect()
  }
}, [connect, disconnect])
```

---

#### 🛡️ 실제 동작 분석

##### **의존성 재생성 여부 확인**

**connect 함수 (useAudioPublish.js):**
```
const connect = useCallback(async (sessionId, role = 'OWNER') => {
  ...
}, [setConnectionState, setSession, setSubscriber, setReceiving])
```

**disconnect 함수 (useAudioPublish.js):**
```
const disconnect = useCallback(async () => {
  ...
}, [reset])
```

##### **Zustand 액션의 안정성:**
- `setConnectionState`, `setSession`, `setSubscriber`, `setReceiving`, `reset` 등은 **모두 Zustand 액션**
- Zustand 액션은 **항상 동일한 참조**를 유지함 (재생성되지 않음)
- 따라서 `connect`와 `disconnect` 함수도 **재생성되지 않음**

##### **결론:**
- ✅ `useEffect`는 **마운트 시 1회만 실행**됨
- ✅ 의존성 배열에 `[connect, disconnect]`를 넣어도 **재실행되지 않음**
- ✅ React의 `exhaustive-deps` 린트 규칙을 따른 올바른 코드

---

#### 🎯 판단 근거

##### ✅ **현재 코드가 안전한 이유**

1. **Zustand의 안정적인 참조**
   - Zustand store의 액션은 재생성되지 않음
   - `useCallback`의 의존성이 변하지 않으므로 함수도 변하지 않음

2. **추가 방어 장치**
   - Hook 내부에서 `isConnected()` 체크
   - 이미 연결된 경우 재연결 시도하지 않음

3. **cleanup 함수**
   - 언마운트 시 `disconnect()` 호출
   - 메모리 누수 방지

##### ⚠️ **리뷰어의 우려가 타당한 경우**

만약 다음과 같은 상황이라면 문제가 될 수 있음:
- `useCallback`을 사용하지 않은 경우
- 의존성 배열에 컴포넌트 내부 변수가 포함된 경우
- Zustand 대신 `useState`를 사용한 경우

하지만 **현재 코드는 위 케이스에 해당하지 않음**

---

#### 📊 비교 분석

| 접근 방식 | 장점 | 단점 | 권장도 |
|----------|------|------|--------|
| **현재: [connect, disconnect]** | ✅ 린트 규칙 준수<br>✅ 명시적 의존성<br>✅ 안전 | - | ⭐️⭐️⭐️ 권장 |
| **제안 1: []** | ✅ 간결함 | ⚠️ 린트 경고<br>⚠️ 의존성 숨김 | ⭐️ 비권장 |
| **제안 2: connectionState 체크** | ✅ 방어적 | ⚠️ 중복 로직<br>(Hook에 이미 있음) | ⭐️⭐️ 선택 |

---

#### 💡 결론

##### **현재 상태:**
- ✅ 의존성 배열은 **올바르게 작성**됨
- ✅ 실제로 재실행되지 않음 (Zustand 액션의 안정성)
- ✅ React 베스트 프랙티스를 따름

##### **권장 조치:**
- **수정 불필요**: 현재 코드가 가장 올바른 방식
- `[]` 사용은 **린트 규칙 위반**이므로 권장하지 않음
- 추가 `connectionState` 체크는 **중복 로직**이므로 불필요

##### **우선순위:** 없음 (No Action Needed)
- 현재 코드가 이미 최선
- 수정하면 오히려 나빠짐

---

### 📌 이슈 #5: openviduBidirectional audioElement 중복 생성 가능성

#### 🔍 리뷰 의견

**파일:** `Owner/src/features/voice-call/lib/openviduBidirectional.js`

**지적 사항:**
> `audioElement`를 생성할 때 고유 ID 없이 `document.body.appendChild()`로 추가하고 있습니다. 연결이 여러 번 시도되면 오디오 엘리먼트가 DOM에 중복 생성될 수 있습니다. 엘리먼트 생성 전에 기존 엘리먼트가 있는지 확인하고 제거하거나, 고유 ID를 부여하여 관리하면 DOM 누적을 방지할 수 있습니다.

---

#### ✅ 현재 상태 분석

##### **audioElement 생성 코드 (36-40줄):**

```
this.session.on('streamCreated', (event) => {
  console.log('[OpenViduBidirectional] 원격 스트림 수신');

  this.subscriber = this.session.subscribe(event.stream, undefined);

  // 오디오 엘리먼트 생성 및 DOM 추가
  this.audioElement = document.createElement('audio');
  this.audioElement.srcObject = event.stream.getMediaStream();
  this.audioElement.autoplay = true;
  this.audioElement.volume = 1.0;
  document.body.appendChild(this.audioElement);  // ← ID 없음
  ...
});
```

##### **정리 코드 (114-117줄):**

```
if (this.audioElement && this.audioElement.parentNode) {
  this.audioElement.parentNode.removeChild(this.audioElement);
  this.audioElement = null;
}
```

---

#### 🛡️ 실제 위험도 분석

##### **중복 생성이 발생하는 시나리오:**

1. **시나리오 A: 정상적인 disconnect() 호출**
   - `disconnect()` → audioElement 제거 → `this.audioElement = null`
   - 다시 `connect()` → 새로운 audioElement 생성
   - **결과: 중복 없음** ✅

2. **시나리오 B: disconnect() 없이 재연결 시도**
   - 첫 번째 `connect()` → audioElement 생성
   - 두 번째 `connect()` (disconnect 없이) → **중복 생성** ❌

3. **시나리오 C: streamCreated 이벤트가 2번 발생**
   - OpenVidu는 동일 세션에서 stream이 여러 개 올 수 있음
   - 각 stream마다 audioElement 생성 → **중복 생성** ❌

##### **현재 방어 장치:**

**Hook에서 중복 연결 방지 (useBidirectionalCall.js 27-30줄):**
```
if (bidirectionalRef.current?.isConnected()) {
  console.log('[useBidirectionalCall] 이미 연결됨');
  return;
}
```

**결과:**
- 시나리오 B는 Hook 레벨에서 차단됨 ✅
- 시나리오 C는 여전히 가능함 ⚠️

---

#### 🎯 판단 근거

##### ⚠️ **실제 위험도: 낮음 (하지만 개선 가능)**

1. **대부분의 경우 안전:**
   - Hook에서 중복 연결 차단
   - `disconnect()`가 제대로 호출되면 문제없음

2. **극단적인 경우 위험:**
   - 여러 peer가 동시 연결 시 (1:N 통화)
   - `disconnect()` 실패 시
   - 에러 발생 후 재연결 시도 시

3. **방어적 프로그래밍 관점:**
   - ID 부여하거나 기존 element 체크는 **안전장치**로 유용

---

#### 🔧 개선 방향 (선택사항)

##### **옵션 1: 기존 audioElement 체크 후 재사용 (권장)**

```
this.session.on('streamCreated', (event) => {
  // 기존 audioElement가 있으면 제거
  if (this.audioElement && this.audioElement.parentNode) {
    this.audioElement.parentNode.removeChild(this.audioElement);
  }

  // 새로운 audioElement 생성
  this.audioElement = document.createElement('audio');
  this.audioElement.srcObject = event.stream.getMediaStream();
  this.audioElement.autoplay = true;
  this.audioElement.volume = 1.0;
  document.body.appendChild(this.audioElement);
});
```

**장점:**
- 중복 생성 완전 방지
- 기존 로직과 일관성 유지

##### **옵션 2: 고유 ID 부여**

```
this.audioElement = document.createElement('audio');
this.audioElement.id = `openvidu-audio-${sessionId}`; // 고유 ID
this.audioElement.srcObject = event.stream.getMediaStream();
...
```

**장점:**
- DOM에서 쉽게 추적 가능
- 디버깅 시 유용

**단점:**
- sessionId가 같으면 여전히 중복 가능

##### **옵션 3: 조합 (최선)**

```
// 기존 element 제거
if (this.audioElement) {
  this.removeAudioElement();
}

// 새로운 element 생성 (ID 포함)
this.audioElement = document.createElement('audio');
this.audioElement.id = `openvidu-audio-${Date.now()}`; // timestamp로 고유성 보장
this.audioElement.srcObject = event.stream.getMediaStream();
this.audioElement.autoplay = true;
this.audioElement.volume = 1.0;
document.body.appendChild(this.audioElement);
```

---

#### 💡 결론

##### **현재 상태:**
- ⚠️ 중복 생성 가능성은 **이론적으로 존재**함
- ✅ 실무에서는 **대부분 안전**함 (Hook의 방어 장치)
- ⚠️ 방어적 프로그래밍 관점에서는 **개선 여지** 있음

##### **권장 조치:**
- **옵션 1 (권장)**: `streamCreated` 내부에서 기존 element 체크 및 제거
- **우선순위: 중간 (Medium)** - 필수는 아니지만 개선하면 더 안전

##### **실제 영향:**
- 버그 발생 확률: 낮음
- 개선 시 얻는 이득: 방어적 안전성 향상
- 개선 난이도: 매우 쉬움 (5줄 추가)

---

## 📝 참고: 전체 리뷰 항목

| # | 항목 | 상태 | 수정 필요 | 우선순위 |
|---|------|------|----------|---------|
| 1 | RouterProvider useEffect 의존성 | ✅ 문제없음 | ❌ | - |
| 2 | audioElement 메모리 누수 | ✅ 이미 구현됨 | ❌ | - |
| 3 | Sidebar 중복 연결 방지 | ⚠️ 개선 가능 | △ 선택 | 낮음 |
| 4 | Sidebar useEffect 의존성 배열 | ✅ 올바름 | ❌ | - |
| 5 | audioElement 중복 생성 가능성 | ⚠️ 개선 가능 | ✅ 권장 | 중간 |

---

## 🔖 관련 파일

### 이슈 #3, #4 관련
- `Owner/src/widgets/sidebar/ui/Sidebar.jsx` (24-60줄)
- `Owner/src/features/voice-call/hooks/useAudioPublish.js` (22-27줄, 67-78줄)
- `Owner/src/features/voice-call/lib/openviduPublisher.js` (150-152줄)

### 이슈 #5 관련
- `Owner/src/features/voice-call/lib/openviduBidirectional.js` (29-47줄, 114-117줄)
- `Owner/src/features/voice-call/hooks/useBidirectionalCall.js` (27-30줄)

---

## 📅 작성일: 2026-01-27
## 👤 작성자: Frontend Team
## 🔄 최종 업데이트: 2026-01-27 (이슈 #4, #5 추가)
