import os
import glob
import cv2
import numpy as np
import xml.etree.ElementTree as ET
from ultralytics import YOLO
from tqdm import tqdm
import random

# ================= [설정 구간] =================
# 1. 경로 설정 (반드시 본인의 경로가 맞는지 확인하세요)
# 1. 경로 설정 (본인의 환경에 맞게 수정하세요)
# VIDEO_ROOT = "./dataset/videos"   # MP4 파일이 있는 최상위 폴더
VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터"
# XML_ROOT = "./dataset/labels"     # XML 파일이 있는 최상위 폴더
XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\02.라벨링데이터"
SAVE_PATH = "./processed_data"    # 결과(.npy) 저장할 폴더

MODEL_NAME = 'yolo11s-pose.pt'    
SEQUENCE_LENGTH = 30              
TARGET_SIZE = 640                 
CONF_THRESHOLD = 0.5              

# 랜덤 시드 고정
random.seed(42)
np.random.seed(42)

CLASS_MAP = {
    'normal': 0,
    'theft': 1,
    'broken': 2
}

# ================= [함수 1: XML 파싱 및 구간 추출] =================

def get_frame_number(track_element):
    for child in track_element:
        if 'frame' in child.attrib:
            return int(child.get('frame'))
    if 'frame' in track_element.attrib:
        return int(track_element.get('frame'))
    return None

def parse_xml_and_generate_segments(xml_path, video_path):
    """
    XML 정보와 실제 비디오 길이를 결합하여
    이벤트 구간과 일반(Normal) 구간을 완벽하게 계산하는 함수
    """
    try:
        # 1. 실제 영상 길이 측정 (가장 정확함)
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return []
        real_total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()

        # 2. XML 파싱
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        event_segments = []
        # 마스킹용 배열 (True: 이벤트 있음, False: 깨끗함)
        abnormal_mask = np.zeros(real_total_frames + 200, dtype=bool) 

        actions = ['theft', 'broken'] 
        starts = {act: [] for act in actions}
        ends = {act: [] for act in actions}

        for track in root.findall('track'):
            label = track.get('label')
            if not label: continue

            for act in actions:
                if label == f'{act}_start':
                    frame = get_frame_number(track)
                    if frame is not None: starts[act].append(frame)
                elif label == f'{act}_end':
                    frame = get_frame_number(track)
                    if frame is not None: ends[act].append(frame)

        # 3. 이벤트 구간 확정
        for act in actions:
            s_list = sorted(starts[act])
            e_list = sorted(ends[act])
            
            count = min(len(s_list), len(e_list))
            for i in range(count):
                s, e = s_list[i], e_list[i]
                
                if e > s:
                    # 짧은 구간 패딩 (최소 30프레임 확보)
                    duration = e - s
                    if duration < SEQUENCE_LENGTH:
                        missing = SEQUENCE_LENGTH - duration + 4
                        s = max(0, s - (missing // 2))
                        e = min(real_total_frames, e + (missing // 2) + (missing % 2))
                        
                        if (e - s) < SEQUENCE_LENGTH:
                            e = s + SEQUENCE_LENGTH + 1

                    # 영상 길이 초과 방지
                    s = max(0, s)
                    e = min(real_total_frames, e)

                    event_segments.append({
                        'label': CLASS_MAP[act],
                        'start': s, 
                        'end': e,
                        'type': 'event'
                    })
                    abnormal_mask[s:e] = True # 마킹

        # 4. [핵심] 일반(Normal) 구간 '빈 공간 찾기' 알고리즘
        normal_segments = []
        
        # 목표 개수 설정
        if len(event_segments) == 0:
            target_normal = 5
        else:
            target_normal = int(len(event_segments) * 10)

        # 마스크에서 False(빈 공간)인 구간들을 연속된 덩어리로 찾음
        # 예: [False, False, False, True, True, False, False...]
        # -> gaps = [(0, 3), (5, 7)...]
        
        gaps = []
        is_gap = False
        gap_start = 0
        
        for i in range(real_total_frames):
            if not abnormal_mask[i]: # 빈 공간이면
                if not is_gap:
                    gap_start = i
                    is_gap = True
            else: # 이벤트 구간이면
                if is_gap:
                    gaps.append((gap_start, i))
                    is_gap = False
        if is_gap: # 마지막 구간 처리
            gaps.append((gap_start, real_total_frames))

        # 찾은 빈 공간(Gap)에서 데이터 추출
        valid_gaps = [g for g in gaps if (g[1] - g[0]) >= SEQUENCE_LENGTH]
        
        if len(valid_gaps) > 0:
            for _ in range(target_normal):
                # 랜덤한 Gap 선택
                gap = random.choice(valid_gaps)
                gap_len = gap[1] - gap[0]
                
                # Gap 안에서 랜덤 시작점 선택
                max_start = gap[1] - SEQUENCE_LENGTH
                if max_start >= gap[0]:
                    rand_start = random.randint(gap[0], max_start)
                    rand_end = rand_start + SEQUENCE_LENGTH
                    
                    normal_segments.append({
                        'label': CLASS_MAP['normal'],
                        'start': rand_start,
                        'end': rand_end,
                        'type': 'normal'
                    })
        
        # 디버깅: Normal 생성 개수 확인
        # if len(normal_segments) == 0:
        #     print(f"⚠️ Warning: No normal segments generated for {os.path.basename(video_path)}")

        return event_segments + normal_segments

    except Exception as e:
        print(f"Error processing {xml_path}: {e}")
        return []

# ================= [함수 2: 좌표 추출 (사람 중심 정규화)] =================

def extract_keypoints(video_path, segments, model):
    X_chunk = []
    y_chunk = []
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened(): return [], []

    segments.sort(key=lambda x: x['start'])

    for seg in segments:
        start_f = seg['start']
        end_f = seg['end']
        label = seg['label']
        
        if (end_f - start_f) < SEQUENCE_LENGTH: continue

        cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
        curr_f = start_f
        
        buffer = [] 
        
        while curr_f < end_f:
            ret, frame = cap.read()
            if not ret: break
            
            results = model.predict(frame, conf=CONF_THRESHOLD, verbose=False, imgsz=TARGET_SIZE, device=0)
            
            if len(results[0].boxes) > 0 and len(results[0].keypoints) > 0:
                # Box Norm
                box = results[0].boxes.xyxy.cpu().numpy()[0]
                box_x1, box_y1, box_x2, box_y2 = box
                box_w = max(box_x2 - box_x1, 1e-6)
                box_h = max(box_y2 - box_y1, 1e-6)
                
                kpts = results[0].keypoints.xy.cpu().numpy()[0]
                
                normalized_kpts = np.copy(kpts)
                normalized_kpts[:, 0] = (kpts[:, 0] - box_x1) / box_w
                normalized_kpts[:, 1] = (kpts[:, 1] - box_y1) / box_h
                normalized_kpts = np.clip(normalized_kpts, 0.0, 1.0)
                
                buffer.append(normalized_kpts.flatten())
            else:
                buffer.append(np.zeros(34))
            
            curr_f += 1
        
        buffer_arr = np.array(buffer)
        if len(buffer_arr) >= SEQUENCE_LENGTH:
            for i in range(len(buffer_arr) - SEQUENCE_LENGTH + 1):
                X_chunk.append(buffer_arr[i : i+SEQUENCE_LENGTH])
                y_chunk.append(label)

    cap.release()
    return X_chunk, y_chunk

# ================= [메인 실행] =================

def main():
    os.makedirs(SAVE_PATH, exist_ok=True)
    
    print(f"🚀 Loading Model: {MODEL_NAME}...")
    model = YOLO(MODEL_NAME)
    model.to('cuda')
    
    xml_files = glob.glob(os.path.join(XML_ROOT, '**/*.xml'), recursive=True)
    video_files_map = {}
    video_files = glob.glob(os.path.join(VIDEO_ROOT, '**/*.mp4'), recursive=True)
    for v in video_files:
        video_files_map[os.path.basename(v)] = v
        
    print(f"📂 Found {len(xml_files)} XML, {len(video_files)} Videos.")
    print("▶️ Start Processing...")
    
    all_X = []
    all_y = []

    for xml_file in tqdm(xml_files, desc="Processing"):
        # 1. XML에서 파일명 찾기
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            name_node = root.find('.//meta/task/name')
            if name_node is None: continue
            target_filename = name_node.text + ".mp4"
        except: continue

        if target_filename not in video_files_map: continue
        video_full_path = video_files_map[target_filename]
        
        # 2. 파싱 및 세그먼트 생성 (비디오 경로 직접 전달)
        segments = parse_xml_and_generate_segments(xml_file, video_full_path)
        
        if not segments: continue

        # 3. 좌표 추출
        X_data, y_data = extract_keypoints(video_full_path, segments, model)
        
        if len(X_data) > 0:
            all_X.extend(X_data)
            all_y.extend(y_data)

    if len(all_X) > 0:
        final_X = np.array(all_X)
        final_y = np.array(all_y)
        
        print("\n" + "="*40)
        print(" [🎉 최종 결과] ")
        print("="*40)
        print(f"✅ 총 샘플 수: {len(final_y)}")
        print(f"✅ X Shape: {final_X.shape}")
        print(f"📊 클래스 분포:")
        print(f"   - Normal (0): {np.sum(final_y==0)}개")
        print(f"   - Theft  (1): {np.sum(final_y==1)}개")
        print(f"   - Broken (2): {np.sum(final_y==2)}개")
        print("="*40)
        
        np.save(os.path.join(SAVE_PATH, 'train_X.npy'), final_X)
        np.save(os.path.join(SAVE_PATH, 'train_y.npy'), final_y)
        print(f"💾 Saved to {SAVE_PATH}")
    else:
        print("❌ 데이터 추출 실패")

if __name__ == "__main__":
    main()