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
    call_start_time, call_end_time,
    session_id,  -- UUID 자동 생성
    is_deleted, created_at, updated_at
) VALUES

-- 팀원 1: Store 1 (부산)
(1, 1, 'SSAFY 과자점 부산점', '부산광역시 강서구 녹산산업중로',
 '안녕하세요! 즐거운 쇼핑 되세요.', 'voice/greeting_voice.mp3',
 '고객님, 상품 확인이 필요합니다.', 'voice/suspicious_voice.mp3',
 '고객님, 장시간 머무르고 계십니다. 도움이 필요하신가요?', 'voice/longterm_voice.mp3',
 true, true, '09:00:00', '22:00:00',
 'c0403777-dc3f-47ff-9d59-63d1fef0616b',  -- 고정 UUID
 false, NOW(), NOW()),

-- 팀원 2: Store 2 (서울 역삼)
(2, 1, '냠냠 무인과자점 역삼점', '서울특별시 강남구 테헤란로 212',
 '안녕하세요! 즐거운 쇼핑 되세요.', 'voice/greeting_voice.mp3',
 '고객님, 상품 확인이 필요합니다.', 'voice/suspicious_voice.mp3',
 '고객님, 장시간 머무르고 계십니다. 도움이 필요하신가요?', 'voice/longterm_voice.mp3',
 true, false, '09:00:00', '22:00:00',
 'a1b2c3d4-e5f6-4a5b-9c8d-7e6f5a4b3c2d',  -- 고정 UUID
 false, NOW(), NOW()),

-- 팀원 3: Store 3 (광주)
(3, 1, 'VODA 간식가게 광주점', '광주광역시 북구 첨단과기로',
 '안녕하세요! 즐거운 쇼핑 되세요.', 'voice/greeting_voice.mp3',
 '고객님, 상품 확인이 필요합니다.', 'voice/suspicious_voice.mp3',
 '고객님, 장시간 머무르고 계십니다. 도움이 필요하신가요?', 'voice/longterm_voice.mp3',
 true, true, '09:00:00', '22:00:00',
 '12345678-9abc-def0-1234-56789abcdef0',  -- 고정 UUID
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
-- [REMOVED] kiosk 테이블은 사용하지 않습니다 (localStorage storeId 사용)

-- ==========================================
-- 7. 시퀀스 초기화 (Auto Increment 충돌 방지)
-- ==========================================
-- 모든 테이블의 시퀀스를 현재 MAX 값으로 설정하여
-- 새로운 데이터 삽입 시 ID 충돌을 방지합니다.
SELECT setval('users_user_id_seq', (SELECT COALESCE(MAX(user_id), 0) FROM users));
SELECT setval('stores_store_id_seq', (SELECT COALESCE(MAX(store_id), 0) FROM stores));
SELECT setval('cameras_camera_id_seq', (SELECT COALESCE(MAX(camera_id), 0) FROM cameras));
