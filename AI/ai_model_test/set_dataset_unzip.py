import cv2
import os
import zipfile
import tempfile
import shutil
import xml.etree.ElementTree as ET
import numpy as np
from tqdm import tqdm
from ultralytics import YOLO

# ==================== [경로 설정 구역] ====================
# 1. 원천 데이터 (ZIP 파일 경로)
# # 예: Training/01.원천데이터/TS_02.구매행동_02.선택_2.zip



# # 2. 라벨링 데이터 (XML이 들어있는 폴더 경로)
# # 예: Training/02.라벨링데이터/TL_02.구매행동_02.선택
# XML_DIR_PATH = 'Training/02.라벨링데이터/TL_02.구매행동_02.선택'

# # 3. 결과 저장 경로
# OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test"
# TARGET_FPS = 10


# =================== test
# ZIP_FILE_PATH =r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test\video\C_2_2_4_BU_DYA_08-29_10-41-37_CB_RGB_DF1_M1_F1.zip"
# XML_DIR_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test\xml"
# OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test_result"

# 상품선택 훈련
# ZIP_FILE_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_02.구매행동_02.선택_2.zip"
# XML_DIR_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\01-1.정식개방데이터\Training\02.라벨링데이터\TL_02.구매행동_02.선택"
# OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\croped_video\train"

# 상품선택 검증
ZIP_FILE_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\01-1.정식개방데이터\Validation\01.원천데이터\VS_02.구매행동_02.선택.zip"
XML_DIR_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\01-1.정식개방데이터\Validation\02.라벨링데이터\VL_02.구매행동_02.선택"
OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\croped_video\validation"

# 절도 훈련
# ZIP_FILE_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_03.이상행동_12.절도.zip"
# XML_DIR_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\02.라벨링데이터\TL_03.이상행동_12.절도"
# OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\croped_video\train"


# 절도 검증
# ZIP_FILE_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Validation\01.원천데이터\VS_03.이상행동_12.절도.zip"
# XML_DIR_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Validation\02.라벨링데이터\VL_03.이상행동_12.절도"
# OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\croped_video\validation"




# 최종 결과물 크기 (이 크기로 고정됨)
TARGET_SIZE = (256, 256) 
MARGIN_RATIO = 0.5       # 사람 주변 여백 비율 (40%)
MIN_NORMAL_DURATION = 30 # Normal 구간 최소 길이 (약 1초)
MIN_PERSON_RATIO = 0.3   # [핵심] 구간 내에서 사람이 최소 30% 이상 등장해야 저장
# =====================================================

# 상품선택 xml 구간 설정
def parse_xml_select_points(xml_content):
    try:
        root = ET.fromstring(xml_content)
        start_frames, end_frames = [], []
        for track in root.findall('.//track'):
            label = track.get('label')
            if label == 'select_start':
                for item in track:
                    if item.get('outside') == '0': start_frames.append(int(item.get('frame')))
            elif label == 'select_end':
                for item in track:
                    if item.get('outside') == '0': end_frames.append(int(item.get('frame')))
        start_frames.sort(); end_frames.sort()
        segments = []
        count = min(len(start_frames), len(end_frames))
        for i in range(count):
            if start_frames[i] < end_frames[i]: segments.append((start_frames[i], end_frames[i]))
        
        print(segments)

        return segments
    except: return []


# 절도 xml 구간 설정
def parse_xml_theft_points(xml_content, total_video_frames):
    try:
        root = ET.fromstring(xml_content)
        start_frames = []
        for track in root.findall('.//track'):
            label = track.get('label')
            if label == 'theft_start':
                for item in track:
                    if item.get('outside') == '0': start_frames.append(int(item.get('frame')))
           
        start_frames.sort()
        segments = []
        FIXED_DURATION = 18  # 고정 프레임 길이
        
        # 2. 구간 생성 및 유효성 검사
        for start in start_frames:
            end = start + FIXED_DURATION
            
            # [조건] 종료 프레임이 영상 전체 길이를 벗어나지 않는 경우에만 추가
            if end < total_video_frames:
                segments.append((start, end))
            # else:
            #     print(f"Drop segment: {start}~{end} (Total: {total_video_frames})")

        return segments
    except: return []



# [핵심 함수 1] 전체 구간 스캔하여 고정된 좌표(튜브) 계산
def calculate_stationary_bbox(cap, start_f, end_f, model, margin_ratio=0.4):
    min_x, min_y = float('inf'), float('inf')
    max_x, max_y = float('-inf'), float('-inf')
    found_person = False
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
    current_f = start_f
    
    # 1. 구간 스캔 (Pass 1)
    while current_f <= end_f:
        ret, frame = cap.read()
        if not ret: break
        
        # 속도를 위해 conf=0.4 이상만 감지
        results = model(frame, classes=[0], verbose=False, conf=0.4)
        boxes = results[0].boxes
        
        if len(boxes) > 0:
            best_box = max(boxes, key=lambda x: x.conf[0])
            x1, y1, x2, y2 = map(int, best_box.xyxy[0])
            
            min_x = min(min_x, x1); min_y = min(min_y, y1)
            max_x = max(max_x, x2); max_y = max(max_y, y2)
            found_person = True
            
        current_f += 1
        
    h_img, w_img = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)), int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    
    if not found_person:
        cx, cy = w_img // 2, h_img // 2
        return max(0, cx-128), max(0, cy-128), min(w_img, cx+128), min(h_img, cy+128)

    # 2. 마진 추가 (고정 영역 확장)
    w_box = max_x - min_x
    h_box = max_y - min_y
    margin_w = w_box * margin_ratio
    margin_h = h_box * margin_ratio
    
    final_x1 = max(0, int(min_x - margin_w))
    final_y1 = max(0, int(min_y - margin_h))
    final_x2 = min(w_img, int(max_x + margin_w))
    final_y2 = min(h_img, int(max_y + margin_h))
    
    return final_x1, final_y1, final_x2, final_y2

# [핵심 함수 2] 비율 유지 리사이징 (Letterbox)
def resize_with_padding(img, target_size):
    h, w = img.shape[:2]
    tw, th = target_size
    
    # 예외처리: 크롭된 이미지가 0일 경우 검은 화면 반환
    if h == 0 or w == 0:
        return np.zeros((th, tw, 3), dtype=np.uint8)
    
    scale = min(th / h, tw / w)
    new_w = int(w * scale)
    new_h = int(h * scale)
    
    resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
    
    canvas = np.zeros((th, tw, 3), dtype=np.uint8)
    dx = (tw - new_w) // 2
    dy = (th - new_h) // 2
    
    canvas[dy:dy+new_h, dx:dx+new_w] = resized
    return canvas

def process_stationary_tube():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("YOLOv8 모델 로딩 중...")
    yolo_model = YOLO('yolov8n.pt')

    if not os.path.exists(XML_DIR_PATH):
        print("라벨 폴더 없음"); return

    with zipfile.ZipFile(ZIP_FILE_PATH, 'r') as z:
        all_files = z.namelist()
        video_files = [f for f in all_files if f.endswith(('.mp4', '.avi')) and not f.startswith('__MACOSX')]
        
        print(f"영상 개수: {len(video_files)}개 - Stationary Tube 방식 시작")

        for video_path_in_zip in tqdm(video_files):
            temp_path = None
            try:
                # 1. 파일명 매칭
                file_basename = os.path.basename(video_path_in_zip)
                name_only, ext_only = os.path.splitext(file_basename)
                target_xml_path = os.path.join(XML_DIR_PATH, name_only + ".xml")

                # 2. 임시 파일 생성
                with z.open(video_path_in_zip) as source_file:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                        shutil.copyfileobj(source_file, tmp_file)
                        temp_path = tmp_file.name
                
                cap = cv2.VideoCapture(temp_path)
                if not cap.isOpened():
                    if temp_path: os.remove(temp_path)
                    continue
                
                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))   # 전체 프래임 가지고 오기
                original_fps = cap.get(cv2.CAP_PROP_FPS)    # 원본영상의 fps 가져오기

                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))


                if not os.path.exists(target_xml_path): continue

                # 상품 절도 영상
                # with open(target_xml_path, 'r', encoding='utf-8') as f:
                    # xml_content = f.read()
                # if not xml_content: continue

                # segments = parse_xml_theft_points(xml_content, total_frames)


                # 상품선택 영상 저장
                with open(target_xml_path, 'r', encoding='utf-8') as f: segments = parse_xml_select_points(f.read())  
                if not segments: continue                

                for idx, (start_f, end_f) in enumerate(segments):
                    if start_f >= total_frames: continue
                    if end_f >= total_frames: end_f = total_frames - 1
                    
                    # --------------------------------------------------------
                    # Step 1. 고정 튜브 영역 계산 (sx, sy, ex, ey)
                    # --------------------------------------------------------
                    sx, sy, ex, ey = calculate_stationary_bbox(
                        cap, start_f, end_f, yolo_model, margin_ratio=MARGIN_RATIO
                    )
                    
                    # --------------------------------------------------------
                    # Step 2. 영상 저장 (크롭 -> 패딩 리사이즈)
                    # --------------------------------------------------------
                    save_path = os.path.join(OUTPUT_DIR, f"{name_only}_clip{idx+1}_tube{ext_only}")
                    cap.set(cv2.CAP_PROP_POS_FRAMES, start_f) # Rewind
                    
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    out = cv2.VideoWriter(save_path, fourcc, original_fps, TARGET_SIZE)

                    curr = start_f
                    while curr <= end_f:
                        ret, frame = cap.read()
                        if not ret: break
                        
                        # [핵심] 고정된 좌표로 자르기
                        crop_img = frame[sy:ey, sx:ex]
                        
                        # [핵심] 256x256 캔버스에 중앙 배치 (비율 유지)
                        final_frame = resize_with_padding(crop_img, TARGET_SIZE)
                        
                        out.write(final_frame)
                        curr += 1
                    out.release()
                
                cap.release()

            except Exception as e:
                print(f"Error: {e}")
            finally:
                if temp_path and os.path.exists(temp_path):
                    try: os.remove(temp_path)
                    except: pass

if __name__ == "__main__":
    process_stationary_tube()