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
 true, true, gen_random_uuid(), false, NOW(), NOW()),

-- 2호점: 서울 역삼
(2, 1, '냠냠 무인과자 서울 역삼점', '서울특별시 강남구 테헤란로 212',
 '반갑습니다! 24시간 냠냠 무인과자점입니다.', 'https://voice.ssafy.io/welcome_seoul.mp3',
 '가방에 넣으신 상품 확인 부탁드립니다.', 'https://voice.ssafy.io/theft_warning_stern.mp3',
 '매장 이용 시간이 길어지고 있습니다.', 'https://voice.ssafy.io/longterm_seoul.mp3',
 true, false, gen_random_uuid(), false, NOW(), NOW());

-- ==========================================
-- 3. Cameras (점포당 2대씩 필수: KIOSK, MAIN_HALL)
-- ==========================================
INSERT INTO cameras (camera_id, store_id, custom_name, role, is_deleted, created_at, updated_at) VALUES
-- [1호점 부산]
(1, 1, '부산점 입구 키오스크 CAM', 'KIOSK', false, NOW(), NOW()),
(2, 1, '부산점 매장 중앙 CAM', 'MAIN_HALL', false, NOW(), NOW()),

-- [2호점 서울]
(3, 2, '역삼점 결제 포스 CAM', 'KIOSK', false, NOW(), NOW()),
(4, 2, '역삼점 홀 전체 CAM', 'MAIN_HALL', false, NOW(), NOW());

-- ==========================================
-- 4. Products (기본 상품)
-- ==========================================
INSERT INTO products (barcode, name, is_deleted, created_at, updated_at) VALUES
                                                                             ('8801043006009', '농심 새우깡 (봉지)', false, NOW(), NOW()),
                                                                             ('8801043036009', '오리온 포카칩 오리지널 (봉지)', false, NOW(), NOW()),
                                                                             ('8801019605501', '해태 홈런볼 초코 (봉지)', false, NOW(), NOW()),
                                                                             ('8801062261537', '롯데 빼빼로 오리지널 (박스)', false, NOW(), NOW()),
                                                                             ('8801117684004', '오리온 초코파이 12개입 (박스)', false, NOW(), NOW());

-- ==========================================
-- 5. Store Products (점포별 재고)
-- ==========================================
INSERT INTO store_products (barcode, store_id, count, is_deleted, created_at, updated_at) VALUES
-- [1호점: 부산점]
('8801043006009', 1, 50, false, NOW(), NOW()),
('8801043036009', 1, 40, false, NOW(), NOW()),
('8801019605501', 1, 35, false, NOW(), NOW()),
('8801062261537', 1, 100, false, NOW(), NOW()),
('8801117684004', 1, 20, false, NOW(), NOW()),

-- [2호점: 서울 역삼점]
('8801043006009', 2, 120, false, NOW(), NOW()),
('8801043036009', 2, 80, false, NOW(), NOW()),
('8801019605501', 2, 60, false, NOW(), NOW()),
('8801062261537', 2, 200, false, NOW(), NOW()),
('8801117684004', 2, 50, false, NOW(), NOW());

-- ==========================================
-- 6. Videos (CCTV 녹화 영상)
-- 날짜: 2026-02-09 기준 최근 20일치 랜덤
-- ==========================================
-- [부산점] 비디오 100개 생성 (Store ID: 1)
-- 카메라: 1번(키오스크) or 2번(홀) 랜덤 배정
INSERT INTO videos (video_id, video_url, duration, start_date_time, camera_id, is_deleted, created_at, updated_at) VALUES
                                                                                                                       (1, 'https://voda-s3.ssafy.io/videos/busan_001.mp4', 600, '2026-02-08 18:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (2, 'https://voda-s3.ssafy.io/videos/busan_002.mp4', 600, '2026-02-08 17:15:00', 2, false, NOW(), NOW()),
                                                                                                                       (3, 'https://voda-s3.ssafy.io/videos/busan_003.mp4', 600, '2026-02-08 16:45:00', 1, false, NOW(), NOW()),
                                                                                                                       (4, 'https://voda-s3.ssafy.io/videos/busan_004.mp4', 600, '2026-02-08 15:20:00', 2, false, NOW(), NOW()),
                                                                                                                       (5, 'https://voda-s3.ssafy.io/videos/busan_005.mp4', 600, '2026-02-08 14:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (6, 'https://voda-s3.ssafy.io/videos/busan_006.mp4', 600, '2026-02-08 13:00:00', 2, false, NOW(), NOW()),
                                                                                                                       (7, 'https://voda-s3.ssafy.io/videos/busan_007.mp4', 600, '2026-02-08 12:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (8, 'https://voda-s3.ssafy.io/videos/busan_008.mp4', 600, '2026-02-08 11:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (9, 'https://voda-s3.ssafy.io/videos/busan_009.mp4', 600, '2026-02-08 10:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (10, 'https://voda-s3.ssafy.io/videos/busan_010.mp4', 600, '2026-02-08 09:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (11, 'https://voda-s3.ssafy.io/videos/busan_011.mp4', 600, '2026-02-07 20:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (12, 'https://voda-s3.ssafy.io/videos/busan_012.mp4', 600, '2026-02-07 19:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (13, 'https://voda-s3.ssafy.io/videos/busan_013.mp4', 600, '2026-02-07 18:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (14, 'https://voda-s3.ssafy.io/videos/busan_014.mp4', 600, '2026-02-07 17:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (15, 'https://voda-s3.ssafy.io/videos/busan_015.mp4', 600, '2026-02-07 16:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (16, 'https://voda-s3.ssafy.io/videos/busan_016.mp4', 600, '2026-02-07 15:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (17, 'https://voda-s3.ssafy.io/videos/busan_017.mp4', 600, '2026-02-07 14:15:00', 1, false, NOW(), NOW()),
                                                                                                                       (18, 'https://voda-s3.ssafy.io/videos/busan_018.mp4', 600, '2026-02-07 13:20:00', 2, false, NOW(), NOW()),
                                                                                                                       (19, 'https://voda-s3.ssafy.io/videos/busan_019.mp4', 600, '2026-02-07 12:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (20, 'https://voda-s3.ssafy.io/videos/busan_020.mp4', 600, '2026-02-07 10:05:00', 2, false, NOW(), NOW()),
                                                                                                                       (21, 'https://voda-s3.ssafy.io/videos/busan_021.mp4', 600, '2026-02-06 21:00:00', 1, false, NOW(), NOW()),
                                                                                                                       (22, 'https://voda-s3.ssafy.io/videos/busan_022.mp4', 600, '2026-02-06 19:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (23, 'https://voda-s3.ssafy.io/videos/busan_023.mp4', 600, '2026-02-06 18:15:00', 1, false, NOW(), NOW()),
                                                                                                                       (24, 'https://voda-s3.ssafy.io/videos/busan_024.mp4', 600, '2026-02-06 17:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (25, 'https://voda-s3.ssafy.io/videos/busan_025.mp4', 600, '2026-02-06 16:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (26, 'https://voda-s3.ssafy.io/videos/busan_026.mp4', 600, '2026-02-06 15:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (27, 'https://voda-s3.ssafy.io/videos/busan_027.mp4', 600, '2026-02-06 14:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (28, 'https://voda-s3.ssafy.io/videos/busan_028.mp4', 600, '2026-02-06 13:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (29, 'https://voda-s3.ssafy.io/videos/busan_029.mp4', 600, '2026-02-06 11:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (30, 'https://voda-s3.ssafy.io/videos/busan_030.mp4', 600, '2026-02-06 10:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (31, 'https://voda-s3.ssafy.io/videos/busan_031.mp4', 600, '2026-02-05 20:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (32, 'https://voda-s3.ssafy.io/videos/busan_032.mp4', 600, '2026-02-05 19:20:00', 2, false, NOW(), NOW()),
                                                                                                                       (33, 'https://voda-s3.ssafy.io/videos/busan_033.mp4', 600, '2026-02-05 18:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (34, 'https://voda-s3.ssafy.io/videos/busan_034.mp4', 600, '2026-02-05 17:50:00', 2, false, NOW(), NOW()),
                                                                                                                       (35, 'https://voda-s3.ssafy.io/videos/busan_035.mp4', 600, '2026-02-05 16:40:00', 1, false, NOW(), NOW()),
                                                                                                                       (36, 'https://voda-s3.ssafy.io/videos/busan_036.mp4', 600, '2026-02-05 15:20:00', 2, false, NOW(), NOW()),
                                                                                                                       (37, 'https://voda-s3.ssafy.io/videos/busan_037.mp4', 600, '2026-02-05 14:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (38, 'https://voda-s3.ssafy.io/videos/busan_038.mp4', 600, '2026-02-05 13:00:00', 2, false, NOW(), NOW()),
                                                                                                                       (39, 'https://voda-s3.ssafy.io/videos/busan_039.mp4', 600, '2026-02-05 12:40:00', 1, false, NOW(), NOW()),
                                                                                                                       (40, 'https://voda-s3.ssafy.io/videos/busan_040.mp4', 600, '2026-02-05 10:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (41, 'https://voda-s3.ssafy.io/videos/busan_041.mp4', 600, '2026-02-04 22:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (42, 'https://voda-s3.ssafy.io/videos/busan_042.mp4', 600, '2026-02-04 20:15:00', 2, false, NOW(), NOW()),
                                                                                                                       (43, 'https://voda-s3.ssafy.io/videos/busan_043.mp4', 600, '2026-02-04 18:45:00', 1, false, NOW(), NOW()),
                                                                                                                       (44, 'https://voda-s3.ssafy.io/videos/busan_044.mp4', 600, '2026-02-04 16:20:00', 2, false, NOW(), NOW()),
                                                                                                                       (45, 'https://voda-s3.ssafy.io/videos/busan_045.mp4', 600, '2026-02-04 14:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (46, 'https://voda-s3.ssafy.io/videos/busan_046.mp4', 600, '2026-02-04 13:00:00', 2, false, NOW(), NOW()),
                                                                                                                       (47, 'https://voda-s3.ssafy.io/videos/busan_047.mp4', 600, '2026-02-04 11:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (48, 'https://voda-s3.ssafy.io/videos/busan_048.mp4', 600, '2026-02-04 10:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (49, 'https://voda-s3.ssafy.io/videos/busan_049.mp4', 600, '2026-02-03 21:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (50, 'https://voda-s3.ssafy.io/videos/busan_050.mp4', 600, '2026-02-03 19:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (51, 'https://voda-s3.ssafy.io/videos/busan_051.mp4', 600, '2026-02-03 18:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (52, 'https://voda-s3.ssafy.io/videos/busan_052.mp4', 600, '2026-02-03 16:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (53, 'https://voda-s3.ssafy.io/videos/busan_053.mp4', 600, '2026-02-03 15:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (54, 'https://voda-s3.ssafy.io/videos/busan_054.mp4', 600, '2026-02-03 14:00:00', 2, false, NOW(), NOW()),
                                                                                                                       (55, 'https://voda-s3.ssafy.io/videos/busan_055.mp4', 600, '2026-02-03 12:40:00', 1, false, NOW(), NOW()),
                                                                                                                       (56, 'https://voda-s3.ssafy.io/videos/busan_056.mp4', 600, '2026-02-03 11:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (57, 'https://voda-s3.ssafy.io/videos/busan_057.mp4', 600, '2026-02-02 20:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (58, 'https://voda-s3.ssafy.io/videos/busan_058.mp4', 600, '2026-02-02 18:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (59, 'https://voda-s3.ssafy.io/videos/busan_059.mp4', 600, '2026-02-02 17:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (60, 'https://voda-s3.ssafy.io/videos/busan_060.mp4', 600, '2026-02-02 15:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (61, 'https://voda-s3.ssafy.io/videos/busan_061.mp4', 600, '2026-02-02 14:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (62, 'https://voda-s3.ssafy.io/videos/busan_062.mp4', 600, '2026-02-02 13:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (63, 'https://voda-s3.ssafy.io/videos/busan_063.mp4', 600, '2026-02-02 12:00:00', 1, false, NOW(), NOW()),
                                                                                                                       (64, 'https://voda-s3.ssafy.io/videos/busan_064.mp4', 600, '2026-02-02 10:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (65, 'https://voda-s3.ssafy.io/videos/busan_065.mp4', 600, '2026-02-01 22:00:00', 1, false, NOW(), NOW()),
                                                                                                                       (66, 'https://voda-s3.ssafy.io/videos/busan_066.mp4', 600, '2026-02-01 19:50:00', 2, false, NOW(), NOW()),
                                                                                                                       (67, 'https://voda-s3.ssafy.io/videos/busan_067.mp4', 600, '2026-02-01 18:40:00', 1, false, NOW(), NOW()),
                                                                                                                       (68, 'https://voda-s3.ssafy.io/videos/busan_068.mp4', 600, '2026-02-01 16:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (69, 'https://voda-s3.ssafy.io/videos/busan_069.mp4', 600, '2026-02-01 15:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (70, 'https://voda-s3.ssafy.io/videos/busan_070.mp4', 600, '2026-02-01 14:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (71, 'https://voda-s3.ssafy.io/videos/busan_071.mp4', 600, '2026-02-01 12:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (72, 'https://voda-s3.ssafy.io/videos/busan_072.mp4', 600, '2026-02-01 11:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (73, 'https://voda-s3.ssafy.io/videos/busan_073.mp4', 600, '2026-01-31 20:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (74, 'https://voda-s3.ssafy.io/videos/busan_074.mp4', 600, '2026-01-31 18:50:00', 2, false, NOW(), NOW()),
                                                                                                                       (75, 'https://voda-s3.ssafy.io/videos/busan_075.mp4', 600, '2026-01-31 17:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (76, 'https://voda-s3.ssafy.io/videos/busan_076.mp4', 600, '2026-01-31 16:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (77, 'https://voda-s3.ssafy.io/videos/busan_077.mp4', 600, '2026-01-31 15:00:00', 1, false, NOW(), NOW()),
                                                                                                                       (78, 'https://voda-s3.ssafy.io/videos/busan_078.mp4', 600, '2026-01-31 13:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (79, 'https://voda-s3.ssafy.io/videos/busan_079.mp4', 600, '2026-01-31 12:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (80, 'https://voda-s3.ssafy.io/videos/busan_080.mp4', 600, '2026-01-31 11:20:00', 2, false, NOW(), NOW()),
                                                                                                                       (81, 'https://voda-s3.ssafy.io/videos/busan_081.mp4', 600, '2026-01-30 21:00:00', 1, false, NOW(), NOW()),
                                                                                                                       (82, 'https://voda-s3.ssafy.io/videos/busan_082.mp4', 600, '2026-01-30 19:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (83, 'https://voda-s3.ssafy.io/videos/busan_083.mp4', 600, '2026-01-30 18:20:00', 1, false, NOW(), NOW()),
                                                                                                                       (84, 'https://voda-s3.ssafy.io/videos/busan_084.mp4', 600, '2026-01-30 17:00:00', 2, false, NOW(), NOW()),
                                                                                                                       (85, 'https://voda-s3.ssafy.io/videos/busan_085.mp4', 600, '2026-01-30 15:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (86, 'https://voda-s3.ssafy.io/videos/busan_086.mp4', 600, '2026-01-30 14:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (87, 'https://voda-s3.ssafy.io/videos/busan_087.mp4', 600, '2026-01-30 13:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (88, 'https://voda-s3.ssafy.io/videos/busan_088.mp4', 600, '2026-01-30 11:50:00', 2, false, NOW(), NOW()),
                                                                                                                       (89, 'https://voda-s3.ssafy.io/videos/busan_089.mp4', 600, '2026-01-29 20:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (90, 'https://voda-s3.ssafy.io/videos/busan_090.mp4', 600, '2026-01-29 19:10:00', 2, false, NOW(), NOW()),
                                                                                                                       (91, 'https://voda-s3.ssafy.io/videos/busan_091.mp4', 600, '2026-01-29 17:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (92, 'https://voda-s3.ssafy.io/videos/busan_092.mp4', 600, '2026-01-29 16:30:00', 2, false, NOW(), NOW()),
                                                                                                                       (93, 'https://voda-s3.ssafy.io/videos/busan_093.mp4', 600, '2026-01-29 15:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (94, 'https://voda-s3.ssafy.io/videos/busan_094.mp4', 600, '2026-01-29 14:00:00', 2, false, NOW(), NOW()),
                                                                                                                       (95, 'https://voda-s3.ssafy.io/videos/busan_095.mp4', 600, '2026-01-29 12:50:00', 1, false, NOW(), NOW()),
                                                                                                                       (96, 'https://voda-s3.ssafy.io/videos/busan_096.mp4', 600, '2026-01-29 11:40:00', 2, false, NOW(), NOW()),
                                                                                                                       (97, 'https://voda-s3.ssafy.io/videos/busan_097.mp4', 600, '2026-01-28 20:10:00', 1, false, NOW(), NOW()),
                                                                                                                       (98, 'https://voda-s3.ssafy.io/videos/busan_098.mp4', 600, '2026-01-28 18:50:00', 2, false, NOW(), NOW()),
                                                                                                                       (99, 'https://voda-s3.ssafy.io/videos/busan_099.mp4', 600, '2026-01-28 17:30:00', 1, false, NOW(), NOW()),
                                                                                                                       (100, 'https://voda-s3.ssafy.io/videos/busan_100.mp4', 600, '2026-01-28 16:10:00', 2, false, NOW(), NOW());

-- [서울점] 비디오 100개 생성 (Store ID: 2)
-- 카메라: 3번(키오스크) or 4번(홀) 랜덤 배정
INSERT INTO videos (video_id, video_url, duration, start_date_time, camera_id, is_deleted, created_at, updated_at) VALUES
                                                                                                                       (101, 'https://voda-s3.ssafy.io/videos/seoul_101.mp4', 600, '2026-02-08 21:00:00', 3, false, NOW(), NOW()),
                                                                                                                       (102, 'https://voda-s3.ssafy.io/videos/seoul_102.mp4', 600, '2026-02-08 20:10:00', 4, false, NOW(), NOW()),
                                                                                                                       (103, 'https://voda-s3.ssafy.io/videos/seoul_103.mp4', 600, '2026-02-08 19:20:00', 3, false, NOW(), NOW()),
                                                                                                                       (104, 'https://voda-s3.ssafy.io/videos/seoul_104.mp4', 600, '2026-02-08 18:30:00', 4, false, NOW(), NOW()),
                                                                                                                       (105, 'https://voda-s3.ssafy.io/videos/seoul_105.mp4', 600, '2026-02-08 17:40:00', 3, false, NOW(), NOW()),
                                                                                                                       (106, 'https://voda-s3.ssafy.io/videos/seoul_106.mp4', 600, '2026-02-08 16:50:00', 4, false, NOW(), NOW()),
                                                                                                                       (107, 'https://voda-s3.ssafy.io/videos/seoul_107.mp4', 600, '2026-02-08 15:10:00', 3, false, NOW(), NOW()),
                                                                                                                       (108, 'https://voda-s3.ssafy.io/videos/seoul_108.mp4', 600, '2026-02-08 14:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (109, 'https://voda-s3.ssafy.io/videos/seoul_109.mp4', 600, '2026-02-08 13:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (110, 'https://voda-s3.ssafy.io/videos/seoul_110.mp4', 600, '2026-02-08 12:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (111, 'https://voda-s3.ssafy.io/videos/seoul_111.mp4', 600, '2026-02-07 22:00:00', 3, false, NOW(), NOW()),
                                                                                                                       (112, 'https://voda-s3.ssafy.io/videos/seoul_112.mp4', 600, '2026-02-07 21:10:00', 4, false, NOW(), NOW()),
                                                                                                                       (113, 'https://voda-s3.ssafy.io/videos/seoul_113.mp4', 600, '2026-02-07 20:20:00', 3, false, NOW(), NOW()),
                                                                                                                       (114, 'https://voda-s3.ssafy.io/videos/seoul_114.mp4', 600, '2026-02-07 19:30:00', 4, false, NOW(), NOW()),
                                                                                                                       (115, 'https://voda-s3.ssafy.io/videos/seoul_115.mp4', 600, '2026-02-07 18:40:00', 3, false, NOW(), NOW()),
                                                                                                                       (116, 'https://voda-s3.ssafy.io/videos/seoul_116.mp4', 600, '2026-02-07 17:50:00', 4, false, NOW(), NOW()),
                                                                                                                       (117, 'https://voda-s3.ssafy.io/videos/seoul_117.mp4', 600, '2026-02-07 16:10:00', 3, false, NOW(), NOW()),
                                                                                                                       (118, 'https://voda-s3.ssafy.io/videos/seoul_118.mp4', 600, '2026-02-07 15:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (119, 'https://voda-s3.ssafy.io/videos/seoul_119.mp4', 600, '2026-02-07 14:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (120, 'https://voda-s3.ssafy.io/videos/seoul_120.mp4', 600, '2026-02-07 13:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (121, 'https://voda-s3.ssafy.io/videos/seoul_121.mp4', 600, '2026-02-06 21:50:00', 3, false, NOW(), NOW()),
                                                                                                                       (122, 'https://voda-s3.ssafy.io/videos/seoul_122.mp4', 600, '2026-02-06 20:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (123, 'https://voda-s3.ssafy.io/videos/seoul_123.mp4', 600, '2026-02-06 19:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (124, 'https://voda-s3.ssafy.io/videos/seoul_124.mp4', 600, '2026-02-06 18:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (125, 'https://voda-s3.ssafy.io/videos/seoul_125.mp4', 600, '2026-02-06 17:10:00', 3, false, NOW(), NOW()),
                                                                                                                       (126, 'https://voda-s3.ssafy.io/videos/seoul_126.mp4', 600, '2026-02-06 16:00:00', 4, false, NOW(), NOW()),
                                                                                                                       (127, 'https://voda-s3.ssafy.io/videos/seoul_127.mp4', 600, '2026-02-06 15:50:00', 3, false, NOW(), NOW()),
                                                                                                                       (128, 'https://voda-s3.ssafy.io/videos/seoul_128.mp4', 600, '2026-02-06 14:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (129, 'https://voda-s3.ssafy.io/videos/seoul_129.mp4', 600, '2026-02-06 13:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (130, 'https://voda-s3.ssafy.io/videos/seoul_130.mp4', 600, '2026-02-06 12:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (131, 'https://voda-s3.ssafy.io/videos/seoul_131.mp4', 600, '2026-02-05 22:10:00', 3, false, NOW(), NOW()),
                                                                                                                       (132, 'https://voda-s3.ssafy.io/videos/seoul_132.mp4', 600, '2026-02-05 21:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (133, 'https://voda-s3.ssafy.io/videos/seoul_133.mp4', 600, '2026-02-05 20:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (134, 'https://voda-s3.ssafy.io/videos/seoul_134.mp4', 600, '2026-02-05 19:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (135, 'https://voda-s3.ssafy.io/videos/seoul_135.mp4', 600, '2026-02-05 18:50:00', 3, false, NOW(), NOW()),
                                                                                                                       (136, 'https://voda-s3.ssafy.io/videos/seoul_136.mp4', 600, '2026-02-05 17:00:00', 4, false, NOW(), NOW()),
                                                                                                                       (137, 'https://voda-s3.ssafy.io/videos/seoul_137.mp4', 600, '2026-02-05 16:10:00', 3, false, NOW(), NOW()),
                                                                                                                       (138, 'https://voda-s3.ssafy.io/videos/seoul_138.mp4', 600, '2026-02-05 15:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (139, 'https://voda-s3.ssafy.io/videos/seoul_139.mp4', 600, '2026-02-05 14:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (140, 'https://voda-s3.ssafy.io/videos/seoul_140.mp4', 600, '2026-02-05 13:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (141, 'https://voda-s3.ssafy.io/videos/seoul_141.mp4', 600, '2026-02-04 21:50:00', 3, false, NOW(), NOW()),
                                                                                                                       (142, 'https://voda-s3.ssafy.io/videos/seoul_142.mp4', 600, '2026-02-04 20:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (143, 'https://voda-s3.ssafy.io/videos/seoul_143.mp4', 600, '2026-02-04 19:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (144, 'https://voda-s3.ssafy.io/videos/seoul_144.mp4', 600, '2026-02-04 18:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (145, 'https://voda-s3.ssafy.io/videos/seoul_145.mp4', 600, '2026-02-04 17:10:00', 3, false, NOW(), NOW()),
                                                                                                                       (146, 'https://voda-s3.ssafy.io/videos/seoul_146.mp4', 600, '2026-02-04 16:00:00', 4, false, NOW(), NOW()),
                                                                                                                       (147, 'https://voda-s3.ssafy.io/videos/seoul_147.mp4', 600, '2026-02-04 15:50:00', 3, false, NOW(), NOW()),
                                                                                                                       (148, 'https://voda-s3.ssafy.io/videos/seoul_148.mp4', 600, '2026-02-04 14:40:00', 4, false, NOW(), NOW()),
                                                                                                                       (149, 'https://voda-s3.ssafy.io/videos/seoul_149.mp4', 600, '2026-02-04 13:30:00', 3, false, NOW(), NOW()),
                                                                                                                       (150, 'https://voda-s3.ssafy.io/videos/seoul_150.mp4', 600, '2026-02-04 12:20:00', 4, false, NOW(), NOW()),
                                                                                                                       (151, 'https://voda-s3.ssafy.io/videos/seoul_151.mp4', 600, '2026-02-03 22:15:00', 3, false, NOW(), NOW()),
                                                                                                                       (152, 'https://voda-s3.ssafy.io/videos/seoul_152.mp4', 600, '2026-02-03 21:25:00', 4, false, NOW(), NOW()),
                                                                                                                       (153, 'https://voda-s3.ssafy.io/videos/seoul_153.mp4', 600, '2026-02-03 20:35:00', 3, false, NOW(), NOW()),
                                                                                                                       (154, 'https://voda-s3.ssafy.io/videos/seoul_154.mp4', 600, '2026-02-03 19:45:00', 4, false, NOW(), NOW()),
                                                                                                                       (155, 'https://voda-s3.ssafy.io/videos/seoul_155.mp4', 600, '2026-02-03 18:55:00', 3, false, NOW(), NOW()),
                                                                                                                       (156, 'https://voda-s3.ssafy.io/videos/seoul_156.mp4', 600, '2026-02-03 17:05:00', 4, false, NOW(), NOW()),
                                                                                                                       (157, 'https://voda-s3.ssafy.io/videos/seoul_157.mp4', 600, '2026-02-03 16:15:00', 3, false, NOW(), NOW()),
                                                                                                                       (158, 'https://voda-s3.ssafy.io/videos/seoul_158.mp4', 600, '2026-02-03 15:25:00', 4, false, NOW(), NOW()),
                                                                                                                       (159, 'https://voda-s3.ssafy.io/videos/seoul_159.mp4', 600, '2026-02-03 14:35:00', 3, false, NOW(), NOW()),
                                                                                                                       (160, 'https://voda-s3.ssafy.io/videos/seoul_160.mp4', 600, '2026-02-03 13:45:00', 4, false, NOW(), NOW()),
                                                                                                                       (161, 'https://voda-s3.ssafy.io/videos/seoul_161.mp4', 600, '2026-02-02 21:55:00', 3, false, NOW(), NOW()),
                                                                                                                       (162, 'https://voda-s3.ssafy.io/videos/seoul_162.mp4', 600, '2026-02-02 20:45:00', 4, false, NOW(), NOW()),
                                                                                                                       (163, 'https://voda-s3.ssafy.io/videos/seoul_163.mp4', 600, '2026-02-02 19:35:00', 3, false, NOW(), NOW()),
                                                                                                                       (164, 'https://voda-s3.ssafy.io/videos/seoul_164.mp4', 600, '2026-02-02 18:25:00', 4, false, NOW(), NOW()),
                                                                                                                       (165, 'https://voda-s3.ssafy.io/videos/seoul_165.mp4', 600, '2026-02-02 17:15:00', 3, false, NOW(), NOW()),
                                                                                                                       (166, 'https://voda-s3.ssafy.io/videos/seoul_166.mp4', 600, '2026-02-02 16:05:00', 4, false, NOW(), NOW()),
                                                                                                                       (167, 'https://voda-s3.ssafy.io/videos/seoul_167.mp4', 600, '2026-02-02 15:55:00', 3, false, NOW(), NOW()),
                                                                                                                       (168, 'https://voda-s3.ssafy.io/videos/seoul_168.mp4', 600, '2026-02-02 14:45:00', 4, false, NOW(), NOW()),
                                                                                                                       (169, 'https://voda-s3.ssafy.io/videos/seoul_169.mp4', 600, '2026-02-02 13:35:00', 3, false, NOW(), NOW()),
                                                                                                                       (170, 'https://voda-s3.ssafy.io/videos/seoul_170.mp4', 600, '2026-02-02 12:25:00', 4, false, NOW(), NOW()),
                                                                                                                       (171, 'https://voda-s3.ssafy.io/videos/seoul_171.mp4', 600, '2026-02-01 22:20:00', 3, false, NOW(), NOW()),
                                                                                                                       (172, 'https://voda-s3.ssafy.io/videos/seoul_172.mp4', 600, '2026-02-01 21:30:00', 4, false, NOW(), NOW()),
                                                                                                                       (173, 'https://voda-s3.ssafy.io/videos/seoul_173.mp4', 600, '2026-02-01 20:40:00', 3, false, NOW(), NOW()),
                                                                                                                       (174, 'https://voda-s3.ssafy.io/videos/seoul_174.mp4', 600, '2026-02-01 19:50:00', 4, false, NOW(), NOW()),
                                                                                                                       (175, 'https://voda-s3.ssafy.io/videos/seoul_175.mp4', 600, '2026-02-01 19:00:00', 3, false, NOW(), NOW()),
                                                                                                                       (176, 'https://voda-s3.ssafy.io/videos/seoul_176.mp4', 600, '2026-02-01 17:10:00', 4, false, NOW(), NOW()),
                                                                                                                       (177, 'https://voda-s3.ssafy.io/videos/seoul_177.mp4', 600, '2026-02-01 16:20:00', 3, false, NOW(), NOW()),
                                                                                                                       (178, 'https://voda-s3.ssafy.io/videos/seoul_178.mp4', 600, '2026-02-01 15:30:00', 4, false, NOW(), NOW()),
                                                                                                                       (179, 'https://voda-s3.ssafy.io/videos/seoul_179.mp4', 600, '2026-02-01 14:40:00', 3, false, NOW(), NOW()),
                                                                                                                       (180, 'https://voda-s3.ssafy.io/videos/seoul_180.mp4', 600, '2026-02-01 13:50:00', 4, false, NOW(), NOW()),
                                                                                                                       (181, 'https://voda-s3.ssafy.io/videos/seoul_181.mp4', 600, '2026-01-31 22:00:00', 3, false, NOW(), NOW()),
                                                                                                                       (182, 'https://voda-s3.ssafy.io/videos/seoul_182.mp4', 600, '2026-01-31 21:10:00', 4, false, NOW(), NOW()),
                                                                                                                       (183, 'https://voda-s3.ssafy.io/videos/seoul_183.mp4', 600, '2026-01-31 20:20:00', 3, false, NOW(), NOW()),
                                                                                                                       (184, 'https://voda-s3.ssafy.io/videos/seoul_184.mp4', 600, '2026-01-31 19:30:00', 4, false, NOW(), NOW()),
                                                                                                                       (185, 'https://voda-s3.ssafy.io/videos/seoul_185.mp4', 600, '2026-01-31 18:40:00', 3, false, NOW(), NOW()),
                                                                                                                       (186, 'https://voda-s3.ssafy.io/videos/seoul_186.mp4', 600, '2026-01-31 17:50:00', 4, false, NOW(), NOW()),
                                                                                                                       (187, 'https://voda-s3.ssafy.io/videos/seoul_187.mp4', 600, '2026-01-31 16:00:00', 3, false, NOW(), NOW()),
                                                                                                                       (188, 'https://voda-s3.ssafy.io/videos/seoul_188.mp4', 600, '2026-01-31 15:10:00', 4, false, NOW(), NOW()),
                                                                                                                       (189, 'https://voda-s3.ssafy.io/videos/seoul_189.mp4', 600, '2026-01-31 14:20:00', 3, false, NOW(), NOW()),
                                                                                                                       (190, 'https://voda-s3.ssafy.io/videos/seoul_190.mp4', 600, '2026-01-31 13:30:00', 4, false, NOW(), NOW()),
                                                                                                                       (191, 'https://voda-s3.ssafy.io/videos/seoul_191.mp4', 600, '2026-01-30 22:15:00', 3, false, NOW(), NOW()),
                                                                                                                       (192, 'https://voda-s3.ssafy.io/videos/seoul_192.mp4', 600, '2026-01-30 21:25:00', 4, false, NOW(), NOW()),
                                                                                                                       (193, 'https://voda-s3.ssafy.io/videos/seoul_193.mp4', 600, '2026-01-30 20:35:00', 3, false, NOW(), NOW()),
                                                                                                                       (194, 'https://voda-s3.ssafy.io/videos/seoul_194.mp4', 600, '2026-01-30 19:45:00', 4, false, NOW(), NOW()),
                                                                                                                       (195, 'https://voda-s3.ssafy.io/videos/seoul_195.mp4', 600, '2026-01-30 18:55:00', 3, false, NOW(), NOW()),
                                                                                                                       (196, 'https://voda-s3.ssafy.io/videos/seoul_196.mp4', 600, '2026-01-30 17:05:00', 4, false, NOW(), NOW()),
                                                                                                                       (197, 'https://voda-s3.ssafy.io/videos/seoul_197.mp4', 600, '2026-01-30 16:15:00', 3, false, NOW(), NOW()),
                                                                                                                       (198, 'https://voda-s3.ssafy.io/videos/seoul_198.mp4', 600, '2026-01-30 15:25:00', 4, false, NOW(), NOW()),
                                                                                                                       (199, 'https://voda-s3.ssafy.io/videos/seoul_199.mp4', 600, '2026-01-29 14:35:00', 3, false, NOW(), NOW()),
                                                                                                                       (200, 'https://voda-s3.ssafy.io/videos/seoul_200.mp4', 600, '2026-01-28 13:45:00', 4, false, NOW(), NOW());
-- ==========================================
-- 7. Events (사건 발생)
-- ==========================================
-- [부산점]

-- [Video 1] 사건 3개
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 1, 'THEFT', 85, '상품 은닉 의심 행동 감지', start_date_time + interval '30 second', start_date_time + interval '1 minute', 'https://voda-s3.ssafy.io/clips/1_1_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_1_1.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 1;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 1, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_1_2.mp4', 'https://voda-s3.ssafy.io/thumbs/1_1_2.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 1;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 1, 'THEFT', 92, '주머니 은닉 시도 감지', start_date_time + interval '5 minute', start_date_time + interval '5 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_1_3.mp4', 'https://voda-s3.ssafy.io/thumbs/1_1_3.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 1;

-- [Video 5] 사건 3개
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 5, 'THEFT', 88, '가방 은닉 시도 감지', start_date_time + interval '40 second', start_date_time + interval '1 minute 10 second', 'https://voda-s3.ssafy.io/clips/1_5_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_5_1.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 5;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 5, 'LONGTERM', 60, '매장 내 장시간 체류 감지', start_date_time + interval '3 minute', start_date_time + interval '4 minute', 'https://voda-s3.ssafy.io/clips/1_5_2.mp4', 'https://voda-s3.ssafy.io/thumbs/1_5_2.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 5;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 5, 'THEFT', 95, '상품 미결제 취식 감지', start_date_time + interval '6 minute', start_date_time + interval '6 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_5_3.mp4', 'https://voda-s3.ssafy.io/thumbs/1_5_3.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 5;

-- [Video 10] 사건 3개
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 10, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_10_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_10_1.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 10;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 10, 'THEFT', 81, '계산대 미태그 통과', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_10_2.mp4', 'https://voda-s3.ssafy.io/thumbs/1_10_2.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 10;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 10, 'THEFT', 89, '상품 은닉 의심 행동 감지', start_date_time + interval '4 minute', start_date_time + interval '4 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_10_3.mp4', 'https://voda-s3.ssafy.io/thumbs/1_10_3.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 10;

-- [Video 15] 사건 3개
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 15, 'THEFT', 90, '주머니 은닉 시도 감지', start_date_time + interval '50 second', start_date_time + interval '1 minute 20 second', 'https://voda-s3.ssafy.io/clips/1_15_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_15_1.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 15;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 15, 'THEFT', 84, '가방 은닉 시도 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_15_2.mp4', 'https://voda-s3.ssafy.io/thumbs/1_15_2.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 15;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 15, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3 minute', start_date_time + interval '3 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_15_3.mp4', 'https://voda-s3.ssafy.io/thumbs/1_15_3.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 15;

-- [Video 20] 사건 3개
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 20, 'THEFT', 93, '계산대 미태그 통과', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_20_1.mp4', 'https://voda-s3.ssafy.io/thumbs/1_20_1.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 20;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 20, 'THEFT', 87, '상품 은닉 의심 행동 감지', start_date_time + interval '3 minute', start_date_time + interval '3 minute 30 second', 'https://voda-s3.ssafy.io/clips/1_20_2.mp4', 'https://voda-s3.ssafy.io/thumbs/1_20_2.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 20;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 20, 'LONGTERM', 55, '매장 내 장시간 체류 감지', start_date_time + interval '5 minute', start_date_time + interval '6 minute', 'https://voda-s3.ssafy.io/clips/1_20_3.mp4', 'https://voda-s3.ssafy.io/thumbs/1_20_3.jpg', false, NOW(), NOW() FROM videos WHERE video_id = 20;

-- [Video 25, 30, 35, 40, 45, 50, 55, 60] 사건 2개씩
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 25, 'THEFT', 88, '가방 은닉 시도 감지', start_date_time + interval '45 second', start_date_time + interval '1 minute 15 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 25;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 25, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 25;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 30, 'THEFT', 91, '상품 미결제 취식 감지', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 30;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 30, 'THEFT', 82, '주머니 은닉 시도 감지', start_date_time + interval '3 minute', start_date_time + interval '3 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 30;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 35, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 35;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 35, 'THEFT', 85, '상품 은닉 의심 행동 감지', start_date_time + interval '4 minute', start_date_time + interval '4 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 35;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 40, 'THEFT', 94, '계산대 미태그 통과', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 40;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 40, 'THEFT', 89, '가방 은닉 시도 감지', start_date_time + interval '3 minute', start_date_time + interval '3 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 40;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 45, 'THEFT', 83, '주머니 은닉 시도 감지', start_date_time + interval '50 second', start_date_time + interval '1 minute 20 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 45;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 45, 'THEFT', 87, '상품 미결제 취식 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 45;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 50, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 50;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 50, 'THEFT', 90, '계산대 미태그 통과', start_date_time + interval '3 minute', start_date_time + interval '3 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 50;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 55, 'THEFT', 86, '상품 은닉 의심 행동 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 55;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 55, 'LONGTERM', 58, '매장 내 장시간 체류 감지', start_date_time + interval '4 minute', start_date_time + interval '5 minute', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 55;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 60, 'THEFT', 92, '가방 은닉 시도 감지', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 60;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 60, 'THEFT', 88, '주머니 은닉 시도 감지', start_date_time + interval '2 minute 30 second', start_date_time + interval '3 minute', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 60;

-- [Video 2, 12, 22 ... 92, 3, 13 ... 93] 사건 1개씩 (19개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 2, 'THEFT', 85, '상품 미결제 취식 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 2;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 12, 'THEFT', 89, '계산대 미태그 통과', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 12;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 22, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 22;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 32, 'THEFT', 91, '가방 은닉 시도 감지', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 32;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 42, 'THEFT', 84, '주머니 은닉 시도 감지', start_date_time + interval '50s', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 42;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 52, 'THEFT', 88, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 52;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 62, 'THEFT', 93, '계산대 미태그 통과', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 62;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 72, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 72;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 82, 'THEFT', 87, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 82;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 92, 'THEFT', 90, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 92;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 3, 'THEFT', 85, '주머니 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 3;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 13, 'THEFT', 92, '상품 은닉 의심 행동 감지', start_date_time + interval '1m 20s', start_date_time + interval '1m 50s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 13;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 23, 'THEFT', 88, '계산대 미태그 통과', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 23;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 33, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 33;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 43, 'THEFT', 94, '상품 미결제 취식 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 43;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 53, 'THEFT', 86, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 53;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 63, 'THEFT', 89, '주머니 은닉 시도 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 63;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 73, 'THEFT', 91, '상품 은닉 의심 행동 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 73;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 83, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 83;

-- [Video 95~99] 사건 3개씩 발생 (총 15개) -> 좀 바쁜 시간대 설정
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 95, 'THEFT', 88, '상품 은닉 의심 행동 감지', start_date_time + interval '40s', start_date_time + interval '1m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 95;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 95, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 95;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 95, 'THEFT', 91, '가방 은닉 시도 감지', start_date_time + interval '5m', start_date_time + interval '5m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 95;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 96, 'THEFT', 82, '주머니 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 96;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 96, 'THEFT', 89, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 96;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 96, 'LONGTERM', 55, '매장 내 장시간 체류 감지', start_date_time + interval '7m', start_date_time + interval '8m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 96;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 97, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 97;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 97, 'THEFT', 94, '계산대 미태그 통과', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 97;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 97, 'THEFT', 87, '상품 은닉 의심 행동 감지', start_date_time + interval '5m', start_date_time + interval '5m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 97;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 98, 'THEFT', 90, '가방 은닉 시도 감지', start_date_time + interval '50s', start_date_time + interval '1m 10s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 98;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 98, 'THEFT', 85, '주머니 은닉 시도 감지', start_date_time + interval '2m 10s', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 98;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 98, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 98;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 99, 'THEFT', 93, '상품 미결제 취식 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 99;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 99, 'THEFT', 88, '계산대 미태그 통과', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 99;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 99, 'LONGTERM', 62, '매장 내 장시간 체류 감지', start_date_time + interval '6m', start_date_time + interval '7m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 99;

-- [Video 90~94] 사건 2개씩 발생 (총 10개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 90, 'THEFT', 86, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 90;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 90, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 90;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 91, 'THEFT', 92, '가방 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 91;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 91, 'THEFT', 84, '주머니 은닉 시도 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 91;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 92, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 92;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 92, 'THEFT', 89, '상품 미결제 취식 감지', start_date_time + interval '5m', start_date_time + interval '5m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 92;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 93, 'THEFT', 95, '계산대 미태그 통과', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 93;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 93, 'THEFT', 83, '상품 은닉 의심 행동 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 93;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 94, 'THEFT', 91, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 94;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 1, 94, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 94;

-- [Video 65~89] 사건 1개씩 발생 (총 25개) - 일반적인 경우
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 65, 'THEFT', 87, '주머니 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 65;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 66, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 66;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 67, 'THEFT', 93, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 67;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 68, 'THEFT', 85, '계산대 미태그 통과', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 68;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 69, 'THEFT', 90, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 69;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 70, 'THEFT', 88, '가방 은닉 시도 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 70;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 71, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 71;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 72, 'THEFT', 84, '주머니 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 72;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 73, 'THEFT', 92, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 73;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 74, 'THEFT', 89, '계산대 미태그 통과', start_date_time + interval '50s', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 74;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 75, 'THEFT', 86, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 75;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 76, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 76;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 77, 'THEFT', 91, '가방 은닉 시도 감지', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 77;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 78, 'THEFT', 83, '주머니 은닉 시도 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 78;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 79, 'THEFT', 88, '상품 미결제 취식 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 79;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 80, 'THEFT', 94, '계산대 미태그 통과', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 80;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 81, 'THEFT', 90, '상품 은닉 의심 행동 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 81;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 82, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 82;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 83, 'THEFT', 85, '가방 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 83;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 84, 'THEFT', 92, '주머니 은닉 시도 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 84;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 85, 'THEFT', 89, '상품 미결제 취식 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 85;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 86, 'THEFT', 87, '계산대 미태그 통과', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 86;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 87, 'THEFT', 93, '상품 은닉 의심 행동 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 87;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 88, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '50s', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 88;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 1, 89, 'THEFT', 91, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 89;

-- [서울점]
-- [Video 101, 105, 110, 115, 120] 사건 3개씩 (15개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 101, 'THEFT', 85, '상품 은닉 의심 행동 감지', start_date_time + interval '30 second', start_date_time + interval '1 minute', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 101;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 101, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 101;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 101, 'THEFT', 92, '주머니 은닉 시도 감지', start_date_time + interval '5 minute', start_date_time + interval '5 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 101;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 105, 'THEFT', 88, '가방 은닉 시도 감지', start_date_time + interval '40 second', start_date_time + interval '1 minute 10 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 105;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 105, 'LONGTERM', 60, '매장 내 장시간 체류 감지', start_date_time + interval '3 minute', start_date_time + interval '4 minute', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 105;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 105, 'THEFT', 95, '상품 미결제 취식 감지', start_date_time + interval '6 minute', start_date_time + interval '6 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 105;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 110, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 110;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 110, 'THEFT', 81, '계산대 미태그 통과', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 110;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 110, 'THEFT', 89, '상품 은닉 의심 행동 감지', start_date_time + interval '4 minute', start_date_time + interval '4 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 110;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 115, 'THEFT', 90, '주머니 은닉 시도 감지', start_date_time + interval '50 second', start_date_time + interval '1 minute 20 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 115;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 115, 'THEFT', 84, '가방 은닉 시도 감지', start_date_time + interval '2 minute', start_date_time + interval '2 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 115;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 115, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3 minute', start_date_time + interval '3 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 115;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 120, 'THEFT', 93, '계산대 미태그 통과', start_date_time + interval '1 minute', start_date_time + interval '1 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 120;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 120, 'THEFT', 87, '상품 은닉 의심 행동 감지', start_date_time + interval '3 minute', start_date_time + interval '3 minute 30 second', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 120;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 120, 'LONGTERM', 55, '매장 내 장시간 체류 감지', start_date_time + interval '5 minute', start_date_time + interval '6 minute', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 120;

-- [Video 125, 130, 135, 140, 145, 150, 155, 160] 사건 2개씩 (16개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 125, 'THEFT', 88, '가방 은닉 시도 감지', start_date_time + interval '45s', start_date_time + interval '1m 15s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 125;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 125, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 125;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 130, 'THEFT', 91, '상품 미결제 취식 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 130;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 130, 'THEFT', 82, '주머니 은닉 시도 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 130;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 135, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 135;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 135, 'THEFT', 85, '상품 은닉 의심 행동 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 135;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 140, 'THEFT', 94, '계산대 미태그 통과', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 140;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 140, 'THEFT', 89, '가방 은닉 시도 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 140;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 145, 'THEFT', 83, '주머니 은닉 시도 감지', start_date_time + interval '50s', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 145;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 145, 'THEFT', 87, '상품 미결제 취식 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 145;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 150, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 150;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 150, 'THEFT', 90, '계산대 미태그 통과', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 150;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 155, 'THEFT', 86, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 155;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 155, 'LONGTERM', 58, '매장 내 장시간 체류 감지', start_date_time + interval '4m', start_date_time + interval '5m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 155;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 160, 'THEFT', 92, '가방 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 160;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 160, 'THEFT', 88, '주머니 은닉 시도 감지', start_date_time + interval '2m 30s', start_date_time + interval '3m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 160;

-- [Video 102, 112... 192, 103, 113... 193] 사건 1개씩 (19개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 102, 'THEFT', 85, '상품 미결제 취식 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 102;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 112, 'THEFT', 89, '계산대 미태그 통과', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 112;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 122, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 122;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 132, 'THEFT', 91, '가방 은닉 시도 감지', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 132;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 142, 'THEFT', 84, '주머니 은닉 시도 감지', start_date_time + interval '50s', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 142;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 152, 'THEFT', 88, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 152;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 162, 'THEFT', 93, '계산대 미태그 통과', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 162;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 172, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 172;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 182, 'THEFT', 87, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 182;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 192, 'THEFT', 90, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 192;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 103, 'THEFT', 85, '주머니 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 103;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 113, 'THEFT', 92, '상품 은닉 의심 행동 감지', start_date_time + interval '1m 20s', start_date_time + interval '1m 50s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 113;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 123, 'THEFT', 88, '계산대 미태그 통과', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 123;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 133, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 133;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 143, 'THEFT', 94, '상품 미결제 취식 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 143;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 153, 'THEFT', 86, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 153;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 163, 'THEFT', 89, '주머니 은닉 시도 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 163;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 173, 'THEFT', 91, '상품 은닉 의심 행동 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 173;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 183, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 183;

-- [Video 195~199] 사건 3개씩 발생 (총 15개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 195, 'THEFT', 89, '상품 은닉 의심 행동 감지', start_date_time + interval '40s', start_date_time + interval '1m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 195;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 195, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 195;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 195, 'THEFT', 92, '가방 은닉 시도 감지', start_date_time + interval '5m', start_date_time + interval '5m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 195;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 196, 'THEFT', 83, '주머니 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 196;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 196, 'THEFT', 90, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 196;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 196, 'LONGTERM', 57, '매장 내 장시간 체류 감지', start_date_time + interval '7m', start_date_time + interval '8m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 196;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 197, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 197;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 197, 'THEFT', 95, '계산대 미태그 통과', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 197;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 197, 'THEFT', 88, '상품 은닉 의심 행동 감지', start_date_time + interval '5m', start_date_time + interval '5m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 197;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 198, 'THEFT', 91, '가방 은닉 시도 감지', start_date_time + interval '50s', start_date_time + interval '1m 10s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 198;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 198, 'THEFT', 86, '주머니 은닉 시도 감지', start_date_time + interval '2m 10s', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 198;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 198, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 198;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 199, 'THEFT', 94, '상품 미결제 취식 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 199;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 199, 'THEFT', 89, '계산대 미태그 통과', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 199;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 199, 'LONGTERM', 61, '매장 내 장시간 체류 감지', start_date_time + interval '6m', start_date_time + interval '7m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 199;

-- [Video 190~194] 사건 2개씩 발생 (총 10개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 190, 'THEFT', 87, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 190;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 190, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 190;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 191, 'THEFT', 93, '가방 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 191;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 191, 'THEFT', 85, '주머니 은닉 시도 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 191;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 192, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 192;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 192, 'THEFT', 90, '상품 미결제 취식 감지', start_date_time + interval '5m', start_date_time + interval '5m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 192;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 193, 'THEFT', 94, '계산대 미태그 통과', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 193;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 193, 'THEFT', 84, '상품 은닉 의심 행동 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 193;

INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 194, 'THEFT', 92, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 194;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at)
SELECT 2, 194, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 194;

-- [Video 165~189] 사건 1개씩 발생 (총 25개)
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 165, 'THEFT', 88, '주머니 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 165;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 166, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 166;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 167, 'THEFT', 94, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 167;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 168, 'THEFT', 86, '계산대 미태그 통과', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 168;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 169, 'THEFT', 91, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 169;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 170, 'THEFT', 89, '가방 은닉 시도 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 170;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 171, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 171;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 172, 'THEFT', 85, '주머니 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 172;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 173, 'THEFT', 93, '상품 미결제 취식 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 173;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 174, 'THEFT', 90, '계산대 미태그 통과', start_date_time + interval '50s', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 174;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 175, 'THEFT', 87, '상품 은닉 의심 행동 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 175;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 176, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 176;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 177, 'THEFT', 92, '가방 은닉 시도 감지', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 177;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 178, 'THEFT', 84, '주머니 은닉 시도 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 178;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 179, 'THEFT', 89, '상품 미결제 취식 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 179;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 180, 'THEFT', 95, '계산대 미태그 통과', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 180;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 181, 'THEFT', 91, '상품 은닉 의심 행동 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 181;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 182, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 182;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 183, 'THEFT', 86, '가방 은닉 시도 감지', start_date_time + interval '1m', start_date_time + interval '1m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 183;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 184, 'THEFT', 93, '주머니 은닉 시도 감지', start_date_time + interval '4m', start_date_time + interval '4m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 184;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 185, 'THEFT', 90, '상품 미결제 취식 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 185;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 186, 'THEFT', 88, '계산대 미태그 통과', start_date_time + interval '1m 30s', start_date_time + interval '2m', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 186;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 187, 'THEFT', 94, '상품 은닉 의심 행동 감지', start_date_time + interval '3m', start_date_time + interval '3m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 187;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 188, 'MISMATCH', 0, '결제 수량 불일치 감지', start_date_time + interval '50s', start_date_time + interval '1m 20s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 188;
INSERT INTO events (store_id, video_id, category, ai_score, ai_message, start_date_time, end_date_time, clip_url, thumbnail_url, is_deleted, created_at, updated_at) SELECT 2, 189, 'THEFT', 92, '가방 은닉 시도 감지', start_date_time + interval '2m', start_date_time + interval '2m 30s', 'dummy', 'dummy', false, NOW(), NOW() FROM videos WHERE video_id = 189;

-- ==========================================
-- 8. AI Detection Items (불일치 사건 상세)
-- ==========================================
INSERT INTO ai_detection_items (event_id, barcode, product_name, count, ai_count, is_deleted, created_at, updated_at)
SELECT
    e.event_id,
    CASE WHEN e.event_id % 3 = 0 THEN '8801043006009' ELSE '8801043036009' END,
    CASE WHEN e.event_id % 3 = 0 THEN '농심 새우깡 (봉지)' ELSE '오리온 포카칩 오리지널 (봉지)' END,
    1, 2, false, NOW(), NOW()
FROM events e
WHERE e.category = 'MISMATCH';

-- ==========================================
-- 9. Alarms
-- ==========================================
INSERT INTO alarms (store_id, event_id, message, is_read, time, is_deleted, created_at, updated_at)
SELECT
    e.store_id,
    e.event_id,
    '[알림] ' || e.ai_message,
    (e.event_id % 2 = 0),
    e.start_date_time,
    false, NOW(), NOW()
FROM events e;

-- ==========================================
-- 10. 시퀀스 초기화 (Auto Increment 충돌 방지)
-- ==========================================
-- 모든 테이블의 시퀀스를 현재 MAX 값으로 설정하여
-- 새로운 데이터 삽입 시 ID 충돌을 방지합니다.
SELECT setval('users_user_id_seq', (SELECT MAX(user_id) FROM users));
SELECT setval('stores_store_id_seq', (SELECT MAX(store_id) FROM stores));
SELECT setval('cameras_camera_id_seq', (SELECT MAX(camera_id) FROM cameras));
SELECT setval('videos_video_id_seq', (SELECT MAX(video_id) FROM videos));
SELECT setval('events_event_id_seq', (SELECT MAX(event_id) FROM events));
SELECT setval('alarms_alarm_id_seq', (SELECT MAX(alarm_id) FROM alarms));
SELECT setval('ai_detection_items_ai_detected_item_id_seq', (SELECT MAX(ai_detected_item_id) FROM ai_detection_items));
