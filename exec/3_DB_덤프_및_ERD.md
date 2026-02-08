# VODA 프로젝트 DB 덤프 파일 및 ERD

## 1. 데이터베이스 개요

| 항목 | 내용 |
|------|------|
| DBMS | PostgreSQL 15 |
| 스키마 | public (기본) |
| 문자셋 | UTF-8 |
| 타임존 | Asia/Seoul |

---

## 2. ERD (Entity Relationship Diagram)

### 2.1 ERD 다이어그램 (텍스트)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                     VODA ERD                                     │
└─────────────────────────────────────────────────────────────────────────────────┘

    ┌──────────────┐
    │    users     │
    ├──────────────┤
    │ PK user_id   │───────────────┐
    │    email     │               │
    │    password  │               │
    │    name      │               │
    │    phone     │               │
    │    ...       │               │
    └──────────────┘               │
            │                      │
            │ 1:N                  │ 1:1 (main_store)
            ▼                      │
    ┌──────────────┐               │
    │    stores    │◄──────────────┘
    ├──────────────┤
    │ PK store_id  │───────┬───────┬───────┬───────┐
    │ FK user_id   │       │       │       │       │
    │    session_id│       │       │       │       │
    │    name      │       │       │       │       │
    │    location  │       │       │       │       │
    │    ...       │       │       │       │       │
    └──────────────┘       │       │       │       │
            │              │       │       │       │
            │ 1:N          │ 1:N   │ 1:N   │ 1:N   │
            ▼              ▼       ▼       ▼       ▼
    ┌──────────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
    │   cameras    │ │  events  │ │  alarms  │ │  store_  │
    ├──────────────┤ ├──────────┤ ├──────────┤ │ products │
    │ PK camera_id │ │ PK event_│ │ PK alarm_│ ├──────────┤
    │ FK store_id  │ │    id    │ │    id    │ │ PK,FK    │
    │    role      │ │ FK store_│ │ FK store_│ │  barcode │
    │    custom_   │ │    id    │ │    id    │ │ PK,FK    │
    │    name      │ │ FK video_│ │ FK event_│ │  store_id│
    │    url       │ │    id    │ │    id    │ │    count │
    └──────────────┘ │    ...   │ │    ...   │ └──────────┘
            │        └──────────┘ └──────────┘       │
            │              │                         │
            │ 1:N          │ 1:N                     │
            ▼              ▼                         │
    ┌──────────────┐ ┌──────────────┐               │
    │    videos    │ │ ai_detection │               │
    ├──────────────┤ │    _items    │               │
    │ PK video_id  │ ├──────────────┤               │
    │ FK camera_id │ │ PK ai_       │               │
    │    video_url │ │    detected_ │               │
    │    thumbnail │ │    item_id   │               │
    │    duration  │ │ FK event_id  │               │
    │    start_dt  │ │ FK barcode   │               │
    └──────────────┘ │    count     │               │
                     │    ai_count  │               │
                     └──────────────┘               │
                            │                       │
                            │                       │
                            ▼                       ▼
                     ┌──────────────┐         ┌──────────────┐
                     │   products   │◄────────│   products   │
                     ├──────────────┤         └──────────────┘
                     │ PK barcode   │
                     │    name      │
                     └──────────────┘
```

### 2.2 관계 요약

| 부모 테이블 | 자식 테이블 | 관계 | 설명 |
|-------------|-------------|------|------|
| users | stores | 1:N | 점주는 여러 점포 소유 가능 |
| users | stores (main_store) | 1:1 | 점주의 대표 점포 |
| stores | cameras | 1:N | 점포당 여러 카메라 |
| stores | events | 1:N | 점포에서 발생한 이벤트 |
| stores | alarms | 1:N | 점포별 알람 |
| stores | store_products | 1:N | 점포별 재고 |
| cameras | videos | 1:N | 카메라별 녹화 영상 |
| videos | events | 1:N | 영상에서 감지된 이벤트 |
| events | ai_detection_items | 1:N | 이벤트에서 감지된 상품 |
| events | alarms | 1:1 | 이벤트당 하나의 알람 |
| products | store_products | 1:N | 상품-점포 재고 연결 |
| products | ai_detection_items | 1:N | AI가 감지한 상품 |

---

## 3. 테이블 스키마 상세

### 3.1 users (점주)

```sql
CREATE TABLE users (
    user_id         BIGSERIAL PRIMARY KEY,
    email           VARCHAR(255) NOT NULL,
    password        VARCHAR(255) NOT NULL,
    name            VARCHAR(50) NOT NULL,
    phone_number    VARCHAR(20) NOT NULL,
    service_agree   BOOLEAN NOT NULL DEFAULT false,
    personal_info_agree BOOLEAN NOT NULL DEFAULT false,
    refresh_token   VARCHAR(500),
    main_store_id   BIGINT REFERENCES stores(store_id),
    is_deleted      BOOLEAN NOT NULL DEFAULT false,
    created_at      TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| user_id | BIGSERIAL | PK | 사용자 ID |
| email | VARCHAR(255) | NOT NULL | 이메일 (로그인 ID) |
| password | VARCHAR(255) | NOT NULL | 비밀번호 (BCrypt 해시) |
| name | VARCHAR(50) | NOT NULL | 이름 |
| phone_number | VARCHAR(20) | NOT NULL | 전화번호 |
| service_agree | BOOLEAN | NOT NULL | 서비스 약관 동의 |
| personal_info_agree | BOOLEAN | NOT NULL | 개인정보 동의 |
| refresh_token | VARCHAR(500) | NULL | JWT 리프레시 토큰 |
| main_store_id | BIGINT | FK | 대표 점포 ID |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

---

### 3.2 stores (점포)

```sql
CREATE TABLE stores (
    store_id            BIGSERIAL PRIMARY KEY,
    user_id             BIGINT NOT NULL REFERENCES users(user_id),
    session_id          VARCHAR(36) NOT NULL UNIQUE,
    name                VARCHAR(50) NOT NULL,
    location            VARCHAR(100) NOT NULL,
    greeting_msg        TEXT,
    greeting_voice_url  VARCHAR(500),
    suspicious_msg      TEXT,
    suspicious_voice_url VARCHAR(500),
    long_term_stay_msg  TEXT,
    long_term_stay_voice_url VARCHAR(500),
    enable_realtime_alarm BOOLEAN NOT NULL DEFAULT true,
    enable_customer_call BOOLEAN NOT NULL DEFAULT true,
    call_start_time     VARCHAR(5) DEFAULT '09:00',
    call_end_time       VARCHAR(5) DEFAULT '22:00',
    is_deleted          BOOLEAN NOT NULL DEFAULT false,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| store_id | BIGSERIAL | PK | 점포 ID |
| user_id | BIGINT | FK, NOT NULL | 소유 점주 ID |
| session_id | VARCHAR(36) | NOT NULL, UNIQUE | OpenVidu 세션 ID (UUID) |
| name | VARCHAR(50) | NOT NULL | 점포명 |
| location | VARCHAR(100) | NOT NULL | 점포 주소 |
| greeting_msg | TEXT | NULL | 환영 메시지 |
| greeting_voice_url | VARCHAR(500) | NULL | 환영 음성 URL |
| suspicious_msg | TEXT | NULL | 의심 행위 메시지 |
| suspicious_voice_url | VARCHAR(500) | NULL | 의심 행위 음성 URL |
| long_term_stay_msg | TEXT | NULL | 장기 체류 메시지 |
| long_term_stay_voice_url | VARCHAR(500) | NULL | 장기 체류 음성 URL |
| enable_realtime_alarm | BOOLEAN | NOT NULL | 실시간 알람 활성화 |
| enable_customer_call | BOOLEAN | NOT NULL | 고객 호출 활성화 |
| call_start_time | VARCHAR(5) | NULL | 호출 시작 시간 (HH:mm) |
| call_end_time | VARCHAR(5) | NULL | 호출 종료 시간 (HH:mm) |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

---

### 3.3 cameras (카메라)

```sql
CREATE TABLE cameras (
    camera_id   BIGSERIAL PRIMARY KEY,
    store_id    BIGINT NOT NULL REFERENCES stores(store_id),
    role        VARCHAR(20) NOT NULL,
    custom_name VARCHAR(50) NOT NULL,
    url         VARCHAR(255),
    is_deleted  BOOLEAN NOT NULL DEFAULT false,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| camera_id | BIGSERIAL | PK | 카메라 ID |
| store_id | BIGINT | FK, NOT NULL | 점포 ID |
| role | VARCHAR(20) | NOT NULL | 역할 (KIOSK, MAIN_HALL) |
| custom_name | VARCHAR(50) | NOT NULL | 사용자 지정 이름 |
| url | VARCHAR(255) | NULL | 카메라 스트림 URL |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

**CameraRole ENUM 값:**
- `KIOSK`: 키오스크 (결제 위치)
- `MAIN_HALL`: 매장 전체

---

### 3.4 products (상품)

```sql
CREATE TABLE products (
    barcode     VARCHAR(50) PRIMARY KEY,
    name        VARCHAR(255) NOT NULL,
    is_deleted  BOOLEAN NOT NULL DEFAULT false,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| barcode | VARCHAR(50) | PK | 바코드 (상품 코드) |
| name | VARCHAR(255) | NOT NULL | 상품명 |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

---

### 3.5 store_products (점포별 재고)

```sql
CREATE TABLE store_products (
    barcode     VARCHAR(50) NOT NULL REFERENCES products(barcode),
    store_id    BIGINT NOT NULL REFERENCES stores(store_id),
    count       INTEGER NOT NULL,
    is_deleted  BOOLEAN NOT NULL DEFAULT false,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    PRIMARY KEY (barcode, store_id)
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| barcode | VARCHAR(50) | PK, FK | 상품 바코드 |
| store_id | BIGINT | PK, FK | 점포 ID |
| count | INTEGER | NOT NULL | 재고 수량 |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

---

### 3.6 videos (영상)

```sql
CREATE TABLE videos (
    video_id        BIGSERIAL PRIMARY KEY,
    camera_id       BIGINT REFERENCES cameras(camera_id),
    video_url       VARCHAR(1023),
    thumbnail_url   VARCHAR(1023),
    duration        INTEGER,
    start_date_time TIMESTAMP,
    is_deleted      BOOLEAN NOT NULL DEFAULT false,
    created_at      TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| video_id | BIGSERIAL | PK | 영상 ID |
| camera_id | BIGINT | FK | 카메라 ID |
| video_url | VARCHAR(1023) | NULL | S3 영상 URL |
| thumbnail_url | VARCHAR(1023) | NULL | S3 썸네일 URL |
| duration | INTEGER | NULL | 영상 길이 (초) |
| start_date_time | TIMESTAMP | NULL | 녹화 시작 시간 |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

---

### 3.7 events (이벤트)

```sql
CREATE TABLE events (
    event_id        BIGSERIAL PRIMARY KEY,
    store_id        BIGINT NOT NULL REFERENCES stores(store_id),
    video_id        BIGINT REFERENCES videos(video_id),
    category        VARCHAR(20) NOT NULL,
    ai_message      VARCHAR(500),
    ai_score        INTEGER,
    start_date_time TIMESTAMP,
    end_date_time   TIMESTAMP,
    clip_url        VARCHAR(1023),
    kiosk_clip_url  VARCHAR(1023),
    thumbnail_url   VARCHAR(1023),
    error_check     BOOLEAN,
    error_comment   VARCHAR(500),
    is_deleted      BOOLEAN NOT NULL DEFAULT false,
    created_at      TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| event_id | BIGSERIAL | PK | 이벤트 ID |
| store_id | BIGINT | FK, NOT NULL | 점포 ID |
| video_id | BIGINT | FK | 원본 영상 ID |
| category | VARCHAR(20) | NOT NULL | 이벤트 유형 |
| ai_message | VARCHAR(500) | NULL | AI 분석 메시지 |
| ai_score | INTEGER | NULL | AI 신뢰도 점수 |
| start_date_time | TIMESTAMP | NULL | 이벤트 시작 시간 |
| end_date_time | TIMESTAMP | NULL | 이벤트 종료 시간 |
| clip_url | VARCHAR(1023) | NULL | 이벤트 클립 URL |
| kiosk_clip_url | VARCHAR(1023) | NULL | 키오스크 클립 URL (MISMATCH용) |
| thumbnail_url | VARCHAR(1023) | NULL | 썸네일 URL |
| error_check | BOOLEAN | NULL | 오류 신고 여부 |
| error_comment | VARCHAR(500) | NULL | 오류 신고 내용 |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

**EventType ENUM 값:**
- `THEFT`: 절도 감지
- `MISMATCH`: 결제 불일치 (AI 감지 vs 실제 결제)
- `LONGTERM`: 장기 체류
- `NORMAL`: 정상

---

### 3.8 ai_detection_items (AI 감지 상품)

```sql
CREATE TABLE ai_detection_items (
    ai_detected_item_id BIGSERIAL PRIMARY KEY,
    event_id            BIGINT NOT NULL REFERENCES events(event_id),
    barcode             VARCHAR(50) REFERENCES products(barcode),
    product_name        VARCHAR(255) NOT NULL,
    count               INTEGER NOT NULL,
    ai_count            INTEGER NOT NULL,
    is_deleted          BOOLEAN NOT NULL DEFAULT false,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| ai_detected_item_id | BIGSERIAL | PK | AI 감지 항목 ID |
| event_id | BIGINT | FK, NOT NULL | 이벤트 ID |
| barcode | VARCHAR(50) | FK | 상품 바코드 |
| product_name | VARCHAR(255) | NOT NULL | 상품명 |
| count | INTEGER | NOT NULL | 실제 결제 수량 |
| ai_count | INTEGER | NOT NULL | AI 감지 수량 |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

---

### 3.9 alarms (알람)

```sql
CREATE TABLE alarms (
    alarm_id    BIGSERIAL PRIMARY KEY,
    store_id    BIGINT NOT NULL REFERENCES stores(store_id),
    event_id    BIGINT NOT NULL UNIQUE REFERENCES events(event_id),
    time        TIMESTAMP NOT NULL,
    message     VARCHAR(255) NOT NULL,
    is_read     BOOLEAN NOT NULL DEFAULT false,
    is_deleted  BOOLEAN NOT NULL DEFAULT false,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMP NOT NULL DEFAULT NOW()
);
```

| 컬럼 | 타입 | NULL | 설명 |
|------|------|------|------|
| alarm_id | BIGSERIAL | PK | 알람 ID |
| store_id | BIGINT | FK, NOT NULL | 점포 ID |
| event_id | BIGINT | FK, NOT NULL, UNIQUE | 이벤트 ID (1:1) |
| time | TIMESTAMP | NOT NULL | 알람 발생 시간 |
| message | VARCHAR(255) | NOT NULL | 알람 메시지 |
| is_read | BOOLEAN | NOT NULL | 읽음 여부 |
| is_deleted | BOOLEAN | NOT NULL | 소프트 삭제 플래그 |
| created_at | TIMESTAMP | NOT NULL | 생성일시 |
| updated_at | TIMESTAMP | NOT NULL | 수정일시 |

---

## 4. 초기 데이터 (data.sql)

### 4.1 초기 사용자

```sql
INSERT INTO users (user_id, email, password, name, phone_number,
                   service_agree, personal_info_agree, is_deleted,
                   created_at, updated_at)
VALUES (1, 'test@ssafy.com',
        '$2a$10$aiGrmsAaqWU6QVv2HZDYEem43QeURJ/Dp7EUJteVqhfMkRHD0/b8K',
        '김싸피', '010-1234-5678',
        true, true, false, NOW(), NOW());
```

**테스트 계정:**
- 이메일: `test@ssafy.com`
- 비밀번호: (해시값 - 실제 비밀번호는 별도 확인 필요)

### 4.2 초기 점포 (3개)

| store_id | name | location | session_id |
|----------|------|----------|------------|
| 1 | SSAFY 과자점 부산점 | 부산광역시 강서구 녹산산업중로 | c0403777-dc3f-47ff-9d59-63d1fef0616b |
| 2 | 냠냠 무인과자점 역삼점 | 서울특별시 강남구 테헤란로 212 | a1b2c3d4-e5f6-4a5b-9c8d-7e6f5a4b3c2d |
| 3 | VODA 간식가게 광주점 | 광주광역시 북구 첨단과기로 | 12345678-9abc-def0-1234-56789abcdef0 |

### 4.3 초기 카메라 (점포당 2대)

| camera_id | store_id | custom_name | role |
|-----------|----------|-------------|------|
| 1 | 1 | 부산점 입구 키오스크 CAM | KIOSK |
| 2 | 1 | 부산점 매장 중앙 CAM | MAIN_HALL |
| 3 | 2 | 역삼점 결제 포스 CAM | KIOSK |
| 4 | 2 | 역삼점 홀 전체 CAM | MAIN_HALL |
| 5 | 3 | 광주점 키오스크 CAM | KIOSK |
| 6 | 3 | 광주점 매장 전체 CAM | MAIN_HALL |

### 4.4 초기 상품

| barcode | name |
|---------|------|
| 8801234001001 | 빼빼로 |
| 8801234002002 | 허니버터칩 |
| 8801234003003 | 오레오 |
| 8801234004004 | 예감 |

### 4.5 초기 재고 (점포별 1000개)

모든 점포에 각 상품 1000개씩 재고 설정

---

## 5. 인덱스 권장 사항

```sql
-- 자주 조회되는 외래키에 인덱스 생성
CREATE INDEX idx_stores_user_id ON stores(user_id);
CREATE INDEX idx_cameras_store_id ON cameras(store_id);
CREATE INDEX idx_videos_camera_id ON videos(camera_id);
CREATE INDEX idx_events_store_id ON events(store_id);
CREATE INDEX idx_events_video_id ON events(video_id);
CREATE INDEX idx_events_category ON events(category);
CREATE INDEX idx_alarms_store_id ON alarms(store_id);
CREATE INDEX idx_ai_detection_items_event_id ON ai_detection_items(event_id);

-- 시간 기반 조회를 위한 인덱스
CREATE INDEX idx_events_start_date_time ON events(start_date_time);
CREATE INDEX idx_alarms_time ON alarms(time);
CREATE INDEX idx_videos_start_date_time ON videos(start_date_time);
```

---

## 6. DB 덤프 및 복원

### 6.1 덤프 생성

```bash
# 전체 데이터베이스 덤프
pg_dump -h localhost -U postgres -d voda -F c -f voda_backup.dump

# SQL 형식 덤프
pg_dump -h localhost -U postgres -d voda -F p -f voda_backup.sql

# 스키마만 덤프
pg_dump -h localhost -U postgres -d voda -s -f voda_schema.sql

# 데이터만 덤프
pg_dump -h localhost -U postgres -d voda -a -f voda_data.sql
```

### 6.2 덤프 복원

```bash
# 데이터베이스 생성
createdb -h localhost -U postgres voda

# 덤프 복원 (custom format)
pg_restore -h localhost -U postgres -d voda voda_backup.dump

# SQL 파일 복원
psql -h localhost -U postgres -d voda -f voda_backup.sql
```

### 6.3 Docker 환경에서 덤프

```bash
# 컨테이너에서 덤프 생성
docker exec voda-db pg_dump -U postgres voda > voda_backup.sql

# 컨테이너로 복원
cat voda_backup.sql | docker exec -i voda-db psql -U postgres -d voda
```

---

## 7. 소프트 삭제 정책

모든 테이블에 `is_deleted` 컬럼이 있으며, 삭제 시 물리적 삭제 대신 `is_deleted = true`로 설정됩니다.

**Hibernate 설정:**
```java
@SQLDelete(sql = "UPDATE table_name SET is_deleted = true WHERE id = ?")
@SQLRestriction("is_deleted = false")
```

조회 시 자동으로 `is_deleted = false` 조건이 적용됩니다.

---

## 8. 타임존 설정

```yaml
# application.yml
spring:
  jpa:
    properties:
      hibernate:
        jdbc:
          time_zone: Asia/Seoul
```

모든 TIMESTAMP 컬럼은 Asia/Seoul 타임존 기준으로 저장됩니다.
