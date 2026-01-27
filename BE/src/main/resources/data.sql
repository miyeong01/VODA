-- ==========================================
-- 0. (선택사항) 혹시 모르니 싹 밀고 시작하고 싶다면 아래 주석 해제
-- TRUNCATE TABLE alarms, events, videos, cameras, stores, users CASCADE;
-- ==========================================

-- 1. User (점주) 생성
INSERT INTO users (user_id, email, password, name, phone_number, service_agree, personal_info_agree, is_deleted, created_at, updated_at)
VALUES (1, 'test@ssafy.com', '$2a$10$aiGrmsAaqWU6QVv2HZDYEem43QeURJ/Dp7EUJteVqhfMkRHD0/b8K', '김싸피', '010-1234-5678', true, true, false, NOW(), NOW())
    ON CONFLICT (user_id) DO NOTHING;

-- 2. Store (점포) 생성
INSERT INTO stores (store_id, user_id, name, location, greeting_msg, greeting_voice_url, suspicious_msg, suspicious_voice_url, long_term_stay_msg, long_term_stay_voice_url, enable_realtime_alarm, enable_customer_call, session_id, is_deleted, created_at, updated_at)
VALUES (1, 1, 'SSAFY 과자점 부산점', '부산광역시 강서구 녹산산업중로', '어서오세요! 맛있는 간식이 가득한 싸피 과자점입니다.', 'https://voice.ssafy.io/welcome.mp3', '고객님, 도움이 필요하신가요?', 'https://voice.ssafy.io/help.mp3', '장시간 체류 중이십니다. 문의사항 있으신가요?', 'https://voice.ssafy.io/stay.mp3', true, false, '550e8400-e29b-41d4-a716-446655440000', false, NOW(), NOW())
    ON CONFLICT (store_id) DO NOTHING;

-- 3. Camera (카메라) 생성
INSERT INTO cameras (camera_id, store_id, custom_name, role, is_deleted, created_at, updated_at)
VALUES (1, 1, '매장 정면 CCTV', 'KIOSK', false, NOW(), NOW())
    ON CONFLICT (camera_id) DO NOTHING;

-- 4. Video (영상) 생성: thumbnail_url 컬럼 삭제
INSERT INTO videos (video_id, video_url, duration, start_date_time, camera_id, is_deleted, created_at, updated_at)
VALUES
    (1, 'https://voda-s3.ssafy.io/videos/cctv_sample_old.mp4', 600, NOW() - INTERVAL '5 days', 1, false, NOW() - INTERVAL '5 days', NOW() - INTERVAL '5 days'),
    (2, 'https://voda-s3.ssafy.io/videos/cctv_sample_recent.mp4', 600, NOW() - INTERVAL '3 hours', 1, false, NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours')
    ON CONFLICT (video_id) DO NOTHING;

-- 5. Event (사건) 생성: thumbnail_url 컬럼 추가
INSERT INTO events (event_id, store_id, video_id, category, ai_message, ai_score, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
VALUES
    (1, 1, NULL, 'THEFT', '젤리 코너 진입 -> 상의 주머니에 은닉 -> 계산대 패스 -> 출구 이동', 88, NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days' + INTERVAL '40 seconds', 'https://voda-s3.ssafy.io/clips/clip_2.mp4', 'https://voda-s3.ssafy.io/thumbs/event_theft_1.jpg', false, NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days'),
    (2, 1, NULL, 'MISMATCH', '스캔: 포카칩(1개) vs 중량 센서: 250g(2개 중량) 감지', 75, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days' + INTERVAL '20 seconds', 'https://voda-s3.ssafy.io/clips/clip_3.mp4', 'https://voda-s3.ssafy.io/thumbs/event_mismatch_1.jpg', false, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days'),
    (3, 1, NULL, 'LONGTERM', '음료 냉장고 앞 30분 이상 체류 (구매 행동 없음)', 55, NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day' + INTERVAL '1800 seconds', 'https://voda-s3.ssafy.io/clips/clip_4.mp4', 'https://voda-s3.ssafy.io/thumbs/event_longterm_1.jpg', false, NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day'),
    (4, 1, 2, 'THEFT', '초콜릿 매대 접근 -> 가방 개방 및 은닉 시도 -> 사각지대 이동', 92, NOW() - INTERVAL '3 hours' + INTERVAL '400 seconds', NOW() - INTERVAL '3 hours' + INTERVAL '440 seconds', 'https://voda-s3.ssafy.io/clips/clip_5.mp4', 'https://voda-s3.ssafy.io/thumbs/recent.jpg', false, NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours')
    ON CONFLICT (event_id) DO NOTHING;

-- 6. Alarm (알림) 생성
INSERT INTO alarms (alarm_id, store_id, event_id, message, is_read, is_deleted, time, created_at, updated_at)
VALUES
    (1, 1, 1, '[절도 의심] 젤리 코너에서 상품 은닉 의심 행동', true, false, NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days'),
    (2, 1, 2, '[수량 불일치] 스캔 수량과 중량 센서 불일치', true, false, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days'),
    (3, 1, 3, '[장기 체류] 30분 이상 매장 내 배회', false, false, NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day'),
    (4, 1, 4, '[절도 의심] 초콜릿 매대 가방 은닉 시도 감지', false, false, NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours', NOW() - INTERVAL '3 hours')
    ON CONFLICT (alarm_id) DO NOTHING;

-- 7. ID 시퀀스(번호표) 동기화
SELECT setval('users_user_id_seq', (SELECT MAX(user_id) FROM users));
SELECT setval('stores_store_id_seq', (SELECT MAX(store_id) FROM stores));
SELECT setval('cameras_camera_id_seq', (SELECT MAX(camera_id) FROM cameras));
SELECT setval('videos_video_id_seq', (SELECT MAX(video_id) FROM videos));
SELECT setval('events_event_id_seq', (SELECT MAX(event_id) FROM events));
SELECT setval('alarms_alarm_id_seq', (SELECT MAX(alarm_id) FROM alarms));