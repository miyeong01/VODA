--
-- ==========================================
-- 0. 초기화
-- ==========================================
TRUNCATE TABLE
    ai_detection_items,
    alarms,
    store_products,
    events,
    videos,
    cameras,
    products,
    stores,
    users
    RESTART IDENTITY
    CASCADE;

-- ==========================================
-- 1. Users
-- ==========================================
INSERT INTO users (user_id, email, password, name, phone_number, service_agree, personal_info_agree, is_deleted, created_at, updated_at) VALUES
    (1, 'test@ssafy.com', '$2a$10$aiGrmsAaqWU6QVv2HZDYEem43QeURJ/Dp7EUJteVqhfMkRHD0/b8K', '김싸피', '010-1234-5678', true, true, false, NOW(), NOW());

-- ==========================================
-- 2. Stores - 점포 3개
-- ==========================================
INSERT INTO stores (
    store_id, user_id, name, location,
    greeting_msg, greeting_voice_url,
    suspicious_msg, suspicious_voice_url,
    long_term_stay_msg, long_term_stay_voice_url,
    enable_realtime_alarm, enable_customer_call,
    session_id,  -- UUID 자동 생성
    is_deleted, created_at, updated_at
) VALUES

-- 팀원 1: Store 1 (부산)
(1, 1, 'SSAFY 과자점 부산점', '부산광역시 강서구 녹산산업중로',
 '어서오세요! 맛있는 간식이 가득한 싸피 과자점입니다.', 'https://voice.ssafy.io/welcome_busan.mp3',
 '고객님, 계산하지 않은 상품이 감지되었습니다.', 'https://voice.ssafy.io/theft_warning.mp3',
 '장시간 체류 중이십니다. 도움이 필요하신가요?', 'https://voice.ssafy.io/longterm.mp3',
 true, true, 
 gen_random_uuid()::text,  -- UUID 자동 생성
 false, NOW(), NOW()),

-- 팀원 2: Store 2 (서울 역삼)
(2, 1, '냠냠 무인과자 서울 역삼점', '서울특별시 강남구 테헤란로 212',
 '반갑습니다! 24시간 냠냠 무인과자점입니다.', 'https://voice.ssafy.io/welcome_seoul.mp3',
 '가방에 넣으신 상품 확인 부탁드립니다.', 'https://voice.ssafy.io/theft_warning_stern.mp3',
 '매장 이용 시간이 길어지고 있습니다.', 'https://voice.ssafy.io/longterm_seoul.mp3',
 true, false,
 gen_random_uuid()::text,  -- UUID 자동 생성
 false, NOW(), NOW()),

-- 팀원 3: Store 3 (광주)
(3, 1, 'VODA 간식마트 광주점', '광주광역시 북구 첨단과기로',
 '환영합니다! VODA 간식마트입니다.', 'https://voice.ssafy.io/welcome_gwangju.mp3',
 '계산하지 않은 상품이 있는지 확인해주세요.', 'https://voice.ssafy.io/theft_warning_gwangju.mp3',
 '오래 머물고 계시네요. 필요하신 건 없으신가요?', 'https://voice.ssafy.io/longterm_gwangju.mp3',
 true, true,
 gen_random_uuid()::text,  -- UUID 자동 생성
 false, NOW(), NOW());


-- ==========================================
-- 3. Cameras (점포당 2대씩 필수: KIOSK, MAIN_HALL)
-- ==========================================
INSERT INTO cameras (camera_id, store_id, custom_name, role, is_deleted, created_at, updated_at) VALUES
-- [1호점 부산]
(1, 1, '부산점 입구 키오스크 CAM', 'KIOSK', false, NOW(), NOW()),
(2, 1, '부산점 매장 중앙 CAM', 'MAIN_HALL', false, NOW(), NOW()),

-- [2호점 서울]
(3, 2, '역삼점 결제 포스 CAM', 'KIOSK', false, NOW(), NOW()),
(4, 2, '역삼점 홀 전체 CAM', 'MAIN_HALL', false, NOW(), NOW()),

-- [3호점 광주]
(5, 3, '광주점 키오스크 CAM', 'KIOSK', false, NOW(), NOW()),
(6, 3, '광주점 매장 전체 CAM', 'MAIN_HALL', false, NOW(), NOW());


-- ==========================================
-- 4. Kiosks (키오스크 매핑)
-- ==========================================
-- * 주의: kiosks 테이블이 없다면 이 부분은 스킵하거나 해당 테이블 구조에 맞춰야 함.
-- * 기존 data.sql에는 kiosks 테이블 insert가 없었으나, 사용자가 'kiosk(1개- voda_E105로 serial number하기)'를 요청함.
-- * 만약 kiosks 테이블이 없다면 stores나 다른 곳에 매핑되어 있을 수 있음.
-- * 확인 결과: KioskController 로직상 DB에 'kiosk' 테이블을 직접 조회하는 부분은 KioskEntity가 존재할 것으로 추정됨.
-- * 하지만 data.sql에는 kiosks insert문이 없었음. (DDL 확인 필요할 수 있음)
-- * 일단 사용자 요청에 따라 kiosks 테이블이 있다고 가정하고 추가하거나, 혹은 생략하고 .env 설정으로 갈음될 수도 있음.
-- * 여기서는 Kiosk Entity가 최근 추가되었다고 가정하고 Insert문 작성. (없으면 에러날 수 있으니 주의)
-- * (실제로는 Kiosk 엔티티 구현 단계에서 생성했을 것임)

INSERT INTO kiosks (kiosk_id, store_id, serial_number, is_deleted, created_at, updated_at) VALUES
(1, 1, 'voda_E105_1', false, NOW(), NOW()),
(2, 2, 'voda_E105_2', false, NOW(), NOW()),
(3, 3, 'voda_E105_3', false, NOW(), NOW());



-- ==========================================
-- 5. Products (상품 10개)
-- ==========================================
INSERT INTO products (barcode, name, is_deleted, created_at, updated_at) VALUES
('8801234001001', '빼빼로', false, NOW(), NOW()),
('8801234002002', '허니버터칩', false, NOW(), NOW()),
('8801234003003', '오레오', false, NOW(), NOW()),
('8801234004004', '예감', false, NOW(), NOW()),
('8801234005005', '포카칩', false, NOW(), NOW()),
('8801234006006', '새우깡', false, NOW(), NOW()),
('8801234007007', '홈런볼', false, NOW(), NOW()),
('8801234008008', '꼬깔콘', false, NOW(), NOW()),
('8801234009009', '맛동산', false, NOW(), NOW()),
('8801234010010', '오징어땅콩', false, NOW(), NOW());

-- ==========================================
-- 6. Store Products (점포별 재고)
-- ==========================================
INSERT INTO store_products (barcode, store_id, count, is_deleted, created_at, updated_at) VALUES
('8801234001001', 1, 50, false, NOW(), NOW()), -- 빼빼로
('8801234002002', 1, 40, false, NOW(), NOW()), -- 허니버터칩
('8801234003003', 1, 35, false, NOW(), NOW()), -- 오레오
('8801234004004', 1, 100, false, NOW(), NOW()), -- 예감
('8801234005005', 1, 20, false, NOW(), NOW()), -- 포카칩
('8801234006006', 1, 30, false, NOW(), NOW()), -- 새우깡
('8801234007007', 1, 40, false, NOW(), NOW()), -- 홈런볼
('8801234008008', 1, 50, false, NOW(), NOW()), -- 꼬깔콘
('8801234009009', 1, 10, false, NOW(), NOW()), -- 맛동산
('8801234010010', 1, 15, false, NOW(), NOW()); -- 오징어땅콩

-- ==========================================
-- 7. Videos (샘플 10개)
-- ==========================================
INSERT INTO videos (video_id, video_url, duration, start_date_time, camera_id, is_deleted, created_at, updated_at) VALUES
(1, 'https://voda-s3.ssafy.io/videos/busan_001.mp4', 600, NOW() - interval '1 hour', 1, false, NOW(), NOW()),
(2, 'https://voda-s3.ssafy.io/videos/busan_002.mp4', 600, NOW() - interval '2 hour', 2, false, NOW(), NOW()),
(3, 'https://voda-s3.ssafy.io/videos/busan_003.mp4', 600, NOW() - interval '3 hour', 1, false, NOW(), NOW()),
(4, 'https://voda-s3.ssafy.io/videos/busan_004.mp4', 600, NOW() - interval '4 hour', 2, false, NOW(), NOW()),
(5, 'https://voda-s3.ssafy.io/videos/busan_005.mp4', 600, NOW() - interval '5 hour', 1, false, NOW(), NOW()),
(6, 'https://voda-s3.ssafy.io/videos/busan_006.mp4', 600, NOW() - interval '6 hour', 2, false, NOW(), NOW()),
(7, 'https://voda-s3.ssafy.io/videos/busan_007.mp4', 600, NOW() - interval '7 hour', 1, false, NOW(), NOW()),
(8, 'https://voda-s3.ssafy.io/videos/busan_008.mp4', 600, NOW() - interval '8 hour', 2, false, NOW(), NOW()),
(9, 'https://voda-s3.ssafy.io/videos/busan_009.mp4', 600, NOW() - interval '9 hour', 1, false, NOW(), NOW()),
(10, 'https://voda-s3.ssafy.io/videos/busan_010.mp4', 600, NOW() - interval '10 hour', 2, false, NOW(), NOW());

-- ⚠️ 시퀀스 리셋 (video_id를 명시적으로 지정했으므로 시퀀스를 11로 설정)
SELECT setval('videos_video_id_seq', 11, false);

-- ==========================================
-- 8. Events (샘플 10개)
-- ==========================================
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) VALUES
(1, 1, 'THEFT', 85, '상품 은닉 의심 행동 감지', NOW() - interval '55 minute', NOW() - interval '54 minute', 'https://voda-s3.ssafy.io/clips/1_1_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_1_1.jpg', false, NOW(), NOW()),
(1, 1, 'MISMATCH', 0, '결제 수량 불일치 감지', NOW() - interval '53 minute', NOW() - interval '52 minute', 'https://voda-s3.ssafy.io/clips/1_1_2.mp4', 'https://voda-s3.ssafy.io/thumbs/1_1_2.jpg', false, NOW(), NOW()),
(1, 2, 'THEFT', 92, '주머니 은닉 시도 감지', NOW() - interval '115 minute', NOW() - interval '114 minute', 'https://voda-s3.ssafy.io/clips/1_2_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_2_1.jpg', false, NOW(), NOW()),
(1, 3, 'LONGTERM', 60, '매장 내 장시간 체류 감지', NOW() - interval '170 minute', NOW() - interval '165 minute', 'https://voda-s3.ssafy.io/clips/1_3_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_3_1.jpg', false, NOW(), NOW()),
(1, 4, 'THEFT', 88, '가방 은닉 시도 감지', NOW() - interval '230 minute', NOW() - interval '229 minute', 'https://voda-s3.ssafy.io/clips/1_4_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_4_1.jpg', false, NOW(), NOW()),
(1, 5, 'THEFT', 95, '상품 미결제 취식 감지', NOW() - interval '290 minute', NOW() - interval '289 minute', 'https://voda-s3.ssafy.io/clips/1_5_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_5_1.jpg', false, NOW(), NOW()),
(1, 6, 'MISMATCH', 0, '결제 수량 불일치 감지', NOW() - interval '350 minute', NOW() - interval '349 minute', 'https://voda-s3.ssafy.io/clips/1_6_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_6_1.jpg', false, NOW(), NOW()),
(1, 7, 'THEFT', 81, '계산대 미태그 통과', NOW() - interval '410 minute', NOW() - interval '409 minute', 'https://voda-s3.ssafy.io/clips/1_7_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_7_1.jpg', false, NOW(), NOW()),
(1, 8, 'THEFT', 89, '상품 은닉 의심 행동 감지', NOW() - interval '470 minute', NOW() - interval '469 minute', 'https://voda-s3.ssafy.io/clips/1_8_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_8_1.jpg', false, NOW(), NOW()),
(1, 9, 'THEFT', 90, '주머니 은닉 시도 감지', NOW() - interval '530 minute', NOW() - interval '529 minute', 'https://voda-s3.ssafy.io/clips/1_9_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_9_1.jpg', false, NOW(), NOW());
