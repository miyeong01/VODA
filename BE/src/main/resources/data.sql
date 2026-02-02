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
    RESTART IDENTITY -- ID값(시퀀스)을 1번으로 초기화
    CASCADE;         -- 외래키(FK)로 연결된 데이터도 강제로 삭제

-- ==========================================
-- 1. Users (점주)
-- ==========================================
INSERT INTO users (user_id, email, password, name, phone_number, service_agree, personal_info_agree, is_deleted, created_at, updated_at) VALUES
    (1, 'test@ssafy.com', '$2a$10$aiGrmsAaqWU6QVv2HZDYEem43QeURJ/Dp7EUJteVqhfMkRHD0/b8K', '김싸피', '010-1234-5678', true, true, false, NOW(), NOW());

-- ==========================================
-- 2. Stores (점포 3개)
-- ==========================================
INSERT INTO stores (store_id, user_id, name, location, greeting_msg, greeting_voice_url, suspicious_msg, suspicious_voice_url, long_term_stay_msg, long_term_stay_voice_url, enable_realtime_alarm, enable_customer_call, session_id, is_deleted, created_at, updated_at) VALUES

-- 1호점: 부산
(1, 1, 'SSAFY 과자점 부산점', '부산광역시 강서구 녹산산업중로',
 '어서오세요! 맛있는 간식이 가득한 싸피 과자점입니다.', 'https://voice.ssafy.io/welcome_busan.mp3',
 '고객님, 계산하지 않은 상품이 감지되었습니다.', 'https://voice.ssafy.io/theft_warning.mp3',
 '장시간 체류 중이십니다. 도움이 필요하신가요?', 'https://voice.ssafy.io/longterm.mp3',
 true, true, 'c0403777-dc3f-47ff-9d59-63d1fef0616b', false, NOW(), NOW()),

-- 2호점: 서울 역삼
(2, 1, '냠냠 무인과자 서울 역삼점', '서울특별시 강남구 테헤란로 212',
 '반갑습니다! 24시간 냠냠 무인과자점입니다.', 'https://voice.ssafy.io/welcome_seoul.mp3',
 '가방에 넣으신 상품 확인 부탁드립니다.', 'https://voice.ssafy.io/theft_warning_stern.mp3',
 '매장 이용 시간이 길어지고 있습니다.', 'https://voice.ssafy.io/longterm_seoul.mp3',
 true, false, gen_random_uuid(), false, NOW(), NOW()),

-- 3호점: 광주
(3, 1, 'VODA 간식마트 광주점', '광주광역시 북구 첨단과기로',
 '환영합니다! VODA 간식마트입니다.', 'https://voice.ssafy.io/welcome_gwangju.mp3',
 '계산하지 않은 상품이 있는지 확인해주세요.', 'https://voice.ssafy.io/theft_warning_gwangju.mp3',
 '오래 머물고 계시네요. 필요하신 건 없으신가요?', 'https://voice.ssafy.io/longterm_gwangju.mp3',
 true, true, gen_random_uuid(), false, NOW(), NOW());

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
-- 4. Products (기본 상품)
-- ==========================================
INSERT INTO products (barcode, name, is_deleted, created_at, updated_at) VALUES
('8801234001001', '빼빼로', false, NOW(), NOW()),
('8801234002002', '허니버터칩', false, NOW(), NOW()),
('8801234003003', '오레오', false, NOW(), NOW()),
('8801234004004', '예감', false, NOW(), NOW());

-- ==========================================
-- 5. Store Products (점포별 재고)
-- ==========================================
INSERT INTO store_products (barcode, store_id, count, is_deleted, created_at, updated_at) VALUES
-- [1호점: 부산점]
('8801234001001', 1, 1000, false, NOW(), NOW()),  -- 빼빼로
('8801234002002', 1, 1000, false, NOW(), NOW()),  -- 허니버터칩
('8801234003003', 1, 1000, false, NOW(), NOW()),  -- 오레오
('8801234004004', 1, 1000, false, NOW(), NOW()), -- 예감

-- [2호점: 서울 역삼점] - 재고 넉넉하게 확보
('8801234001001', 2, 1000, false, NOW(), NOW()),  -- 빼빼로
('8801234002002', 2, 1000, false, NOW(), NOW()),  -- 허니버터칩
('8801234003003', 2, 1000, false, NOW(), NOW()),  -- 오레오
('8801234004004', 2, 1000, false, NOW(), NOW()), -- 예감

-- [3호점: 광주점] - 재고 넉넉하게 확보
('8801234001001', 3, 1000, false, NOW(), NOW()),  -- 빼빼로
('8801234002002', 3, 1000, false, NOW(), NOW()),  -- 허니버터칩
('8801234003003', 3, 1000, false, NOW(), NOW()),  -- 오레오
('8801234004004', 3, 1000, false, NOW(), NOW()); -- 예감

-- ==========================================
-- 6. Kiosks
-- ==========================================
INSERT INTO kiosks (store_id, serial_number, is_deleted, created_at, updated_at) VALUES
(1, 'voda_E105_1', false, NOW(), NOW()),
(2, 'voda_E105_2', false, NOW(), NOW()),
(3, 'voda_E105_3', false, NOW(), NOW());

-- ==========================================
-- 7. 시퀀스 초기화 (Auto Increment 충돌 방지)
-- ==========================================
-- 모든 테이블의 시퀀스를 현재 MAX 값으로 설정하여
-- 새로운 데이터 삽입 시 ID 충돌을 방지합니다.
SELECT setval('users_user_id_seq', (SELECT COALESCE(MAX(user_id), 0) FROM users));
SELECT setval('stores_store_id_seq', (SELECT COALESCE(MAX(store_id), 0) FROM stores));
SELECT setval('cameras_camera_id_seq', (SELECT COALESCE(MAX(camera_id), 0) FROM cameras));
SELECT setval('kiosks_kiosk_id_seq', (SELECT COALESCE(MAX(kiosk_id), 0) FROM kiosks));