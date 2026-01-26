-- ==========================================
-- 2. Store (점포) 생성
-- ==========================================
INSERT INTO stores (
    user_id, name, location,
    greeting_msg, greeting_voice_url,
    suspicious_msg, suspicious_voice_url,
    long_term_stay_msg, long_term_stay_voice_url,
    enable_realtime_alarm, enable_customer_call,
    session_id,
    is_deleted, created_at, updated_at
)
VALUES (
           1, 'SSAFY 과자점 부산점', '부산광역시 강서구 녹산산업중로',
           '어서오세요! 맛있는 간식이 가득한 싸피 과자점입니다.', 'https://voice.ssafy.io/welcome.mp3',
           '고객님, 도움이 필요하신가요?', 'https://voice.ssafy.io/help.mp3',
           '장시간 체류 중이십니다. 문의사항 있으신가요?', 'https://voice.ssafy.io/stay.mp3',
           true, false,
           '550e8400-e29b-41d4-a716-446655440000',
           false, NOW(), NOW()
       );


-- ==========================================
-- 3. Camera (카메라) 생성
-- ==========================================
INSERT INTO cameras (
    store_id, camera_name,
    role,
    is_deleted, created_at, updated_at
)
VALUES (
           (SELECT store_id FROM stores WHERE name = 'SSAFY 과자점 부산점' ORDER BY created_at DESC LIMIT 1),
    '매장 정면 CCTV',
    'KIOSK',
    false, NOW(), NOW()
    );


-- ==========================================
-- 4. Video (영상) 생성
-- ==========================================
INSERT INTO videos (
    video_url, thumbnail_url, duration,
    start_date_time,
    camera_id, is_deleted, created_at, updated_at
)
VALUES
-- Video 1
(
    'https://voda-s3.ssafy.io/videos/cctv_sample_old.mp4',
    'https://voda-s3.ssafy.io/thumbs/old.jpg',
    600,
    NOW() - INTERVAL '5 days',
    (SELECT camera_id FROM cameras WHERE camera_name = '매장 정면 CCTV' LIMIT 1),
    false, NOW() - INTERVAL '5 days', NOW() - INTERVAL '5 days'
    ),
-- Video 2
    (
    'https://voda-s3.ssafy.io/videos/cctv_sample_recent.mp4',
    'https://voda-s3.ssafy.io/thumbs/recent.jpg',
    600,
    NOW() - INTERVAL '3 hours',
    (SELECT camera_id FROM cameras WHERE camera_name = '매장 정면 CCTV' LIMIT 1),
    false, NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours'
    );


-- ==========================================
-- 5. Event (사건) 생성
-- ==========================================

INSERT INTO events (
    store_id, video_id,
    category, ai_message, ai_score,
    start_date_time, end_date_time,
    clip_url,
    is_deleted, created_at, updated_at
)
VALUES
-- 1. [절도] 3일 전 (연결된 Video 없음 - NULL 테스트용)
(
    (SELECT store_id FROM stores LIMIT 1),
    NULL,
    'THEFT', '젤리 코너 진입 -> 상의 주머니에 은닉 -> 계산대 패스 -> 출구 이동', 88,
    NOW() - INTERVAL '3 days',
    NOW() - INTERVAL '3 days' + INTERVAL '40 seconds',
    'https://voda-s3.ssafy.io/clips/clip_2.mp4',
    false, NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days'
    ),

-- 2. [수량 불일치] 2일 전 (연결된 Video 없음)
    (
    (SELECT store_id FROM stores LIMIT 1),
    NULL,
    'MISMATCH', '스캔: 포카칩(1개) vs 중량 센서: 250g(2개 중량) 감지', 75,
    NOW() - INTERVAL '2 days',
    NOW() - INTERVAL '2 days' + INTERVAL '20 seconds',
    'https://voda-s3.ssafy.io/clips/clip_3.mp4',
    false, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days'
    ),

-- 3. [장기 체류] 1일 전 (연결된 Video 없음)
    (
    (SELECT store_id FROM stores LIMIT 1),
    NULL,
    'LONGTERM', '음료 냉장고 앞 30분 이상 체류 (구매 행동 없음)', 55,
    NOW() - INTERVAL '1 day',
    NOW() - INTERVAL '1 day' + INTERVAL '1800 seconds',
    'https://voda-s3.ssafy.io/clips/clip_4.mp4',
    false, NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day'
    ),

-- 4. [절도] 3시간 전 (Video 2에 포함됨)
    (
    (SELECT store_id FROM stores LIMIT 1),
    (SELECT video_id FROM videos ORDER BY created_at DESC LIMIT 1),
    'THEFT', '초콜릿 매대 접근 -> 가방 개방 및 은닉 시도 -> 사각지대 이동', 92,
    NOW() - INTERVAL '3 hours' + INTERVAL '400 seconds', -- 비디오 시작 400초 후 발생
    NOW() - INTERVAL '3 hours' + INTERVAL '440 seconds',
    'https://voda-s3.ssafy.io/clips/clip_5.mp4',
    false, NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours'
    );


-- ==========================================
-- 1. Alarm (알림) 생성
-- ==========================================

INSERT INTO alarms (
    store_id, event_id,
    message, is_read, is_deleted,
    time, created_at, updated_at
)
VALUES
-- 1. [절도 알림] (이미 읽음) - 위에서 만든 젤리 절도 사건 연결
(
    (SELECT store_id FROM stores LIMIT 1),
(SELECT event_id FROM events WHERE category = 'THEFT' ORDER BY created_at ASC LIMIT 1), -- 첫 번째 절도 사건
    '[절도 의심] 젤리 코너에서 상품 은닉 의심 행동', true,
    false, NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days'
    ),
-- 2. [불일치 알림] (이미 읽음)
    (
    (SELECT store_id FROM stores LIMIT 1),
    (SELECT event_id FROM events WHERE category = 'MISMATCH' ORDER BY created_at DESC LIMIT 1),
    '[수량 불일치] 스캔 수량과 중량 센서 불일치', true,
    false, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days'
    ),
-- 3. [장기체류 알림] (안 읽음!)
    (
    (SELECT store_id FROM stores LIMIT 1),
    (SELECT event_id FROM events WHERE category = 'LONGTERM' ORDER BY created_at DESC LIMIT 1),
    '[장기 체류] 30분 이상 매장 내 배회', false,
    false, NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day'
    ),
-- 4. [절도 알림] (안 읽음!) - 최근 초콜릿 사건 연결
    (
    (SELECT store_id FROM stores LIMIT 1),
    (SELECT event_id FROM events WHERE category = 'THEFT' ORDER BY created_at DESC LIMIT 1), -- 가장 최근 절도 사건
    '[절도 의심] 초콜릿 매대 가방 은닉 시도 감지', false,
    false, NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours'
    );