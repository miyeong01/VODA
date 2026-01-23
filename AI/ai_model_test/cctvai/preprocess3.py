import os
import glob
import cv2
import numpy as np
import xml.etree.ElementTree as ET
from ultralytics import YOLO
from tqdm import tqdm
import random
import gc # 가비지 컬렉터 (메모리 청소용)

# ================= [설정 구간] =================
# 1. 경로 설정
VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터"
# VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test"
XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\02.라벨링데이터"
# XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test"
SAVE_PATH = "./processed_data_chunks" # 분할 저장될 폴더

MODEL_NAME = 'yolo11s-pose.pt'    
SEQUENCE_LENGTH = 30              
TARGET_SIZE = 640                 
CONF_THRESHOLD = 0.5              

# ★ 메모리 보호 설정: 5000개 샘플이 모일 때마다 저장하고 메모리 비움
CHUNK_SIZE = 5000 

random.seed(42)
np.random.seed(42)

CLASS_MAP = {'normal': 0, 'theft': 1, 'broken': 2}

# ================= [함수 1: XML 파싱] =================
def get_frame_number(track_element):
    for child in track_element:
        if 'frame' in child.attrib: return int(child.get('frame'))
    if 'frame' in track_element.attrib: return int(track_element.get('frame'))
    return None

def parse_xml_and_generate_segments(xml_path, video_path):
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened(): return []
        real_total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()

        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        event_segments = []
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

        for act in actions:
            s_list = sorted(starts[act])
            e_list = sorted(ends[act])
            count = min(len(s_list), len(e_list))
            for i in range(count):
                s, e = s_list[i], e_list[i]
                if e > s:
                    duration = e - s
                    if duration < SEQUENCE_LENGTH:
                        missing = SEQUENCE_LENGTH - duration + 4
                        s = max(0, s - (missing // 2))
                        e = min(real_total_frames, e + (missing // 2) + (missing % 2))
                        if (e - s) < SEQUENCE_LENGTH: e = s + SEQUENCE_LENGTH + 1
                    
                    s, e = max(0, s), min(real_total_frames, e)
                    event_segments.append({'label': CLASS_MAP[act], 'start': s, 'end': e, 'type': 'event'})
                    abnormal_mask[s:e] = True

        normal_segments = []
        target_normal = 5 if len(event_segments) == 0 else int(len(event_segments) * 1.5)
        
        gaps = []
        is_gap = False; gap_start = 0
        for i in range(real_total_frames):
            if not abnormal_mask[i]:
                if not is_gap: gap_start = i; is_gap = True
            else:
                if is_gap: gaps.append((gap_start, i)); is_gap = False
        if is_gap: gaps.append((gap_start, real_total_frames))

        valid_gaps = [g for g in gaps if (g[1] - g[0]) >= SEQUENCE_LENGTH]
        if len(valid_gaps) > 0:
            for _ in range(target_normal):
                gap = random.choice(valid_gaps)
                max_start = gap[1] - SEQUENCE_LENGTH
                if max_start >= gap[0]:
                    rand_start = random.randint(gap[0], max_start)
                    normal_segments.append({'label': CLASS_MAP['normal'], 'start': rand_start, 'end': rand_start+SEQUENCE_LENGTH, 'type': 'normal'})
        
        return event_segments + normal_segments
    except: return []

# ================= [함수 2: 좌표 추출 (GPU)] =================
def extract_keypoints(video_path, segments, model):
    X_chunk = []
    y_chunk = []
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened(): return [], []

    segments.sort(key=lambda x: x['start'])

    for seg in segments:
        start_f, end_f, label = seg['start'], seg['end'], seg['label']
        if (end_f - start_f) < SEQUENCE_LENGTH: continue

        cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
        curr_f = start_f
        buffer = [] 
        
        while curr_f < end_f:
            ret, frame = cap.read()
            if not ret: break
            
            # GPU 사용
            results = model.predict(frame, conf=CONF_THRESHOLD, verbose=False, imgsz=TARGET_SIZE, device=0)
            
            if len(results[0].boxes) > 0 and len(results[0].keypoints) > 0:
                box = results[0].boxes.xyxy.cpu().numpy()[0]
                box_w = max(box[2] - box[0], 1e-6)
                box_h = max(box[3] - box[1], 1e-6)
                kpts = results[0].keypoints.xy.cpu().numpy()[0]
                
                norm_kpts = np.copy(kpts)
                norm_kpts[:, 0] = (kpts[:, 0] - box[0]) / box_w
                norm_kpts[:, 1] = (kpts[:, 1] - box[1]) / box_h
                norm_kpts = np.clip(norm_kpts, 0.0, 1.0)
                buffer.append(norm_kpts.flatten())
            else:
                buffer.append(np.zeros(34))
            curr_f += 1
        
        if len(buffer) >= SEQUENCE_LENGTH:
            arr = np.array(buffer)
            for i in range(len(arr) - SEQUENCE_LENGTH + 1):
                X_chunk.append(arr[i : i+SEQUENCE_LENGTH])
                y_chunk.append(label)

    cap.release()
    return X_chunk, y_chunk

# ================= [함수 3: 데이터 저장 및 메모리 정리] =================
def save_chunk(X_list, y_list, chunk_idx):
    if not X_list: return
    
    X_arr = np.array(X_list)
    y_arr = np.array(y_list)
    
    save_name_X = os.path.join(SAVE_PATH, f'train_X_part{chunk_idx}.npy')
    save_name_y = os.path.join(SAVE_PATH, f'train_y_part{chunk_idx}.npy')
    
    np.save(save_name_X, X_arr)
    np.save(save_name_y, y_arr)
    print(f"\n💾 [Saved Chunk {chunk_idx}] Samples: {len(y_arr)}")
    
    # 중요: 리스트 비우기 및 메모리 해제
    del X_arr, y_arr
    gc.collect() 

# ================= [메인 실행] =================
def main():
    os.makedirs(SAVE_PATH, exist_ok=True)
    
    print(f"🚀 Loading Model: {MODEL_NAME} (GPU)...")
    model = YOLO(MODEL_NAME)
    model.to('cuda') # GPU 로드
    
    xml_files = glob.glob(os.path.join(XML_ROOT, '**/*.xml'), recursive=True)
    video_files_map = {os.path.basename(v): v for v in glob.glob(os.path.join(VIDEO_ROOT, '**/*.mp4'), recursive=True)}
    
    print(f"📂 Found {len(xml_files)} XML, {len(video_files_map)} Videos.")
    print("▶️ Start Processing (Batch Mode)...")
    
    all_X_buffer = []
    all_y_buffer = []
    chunk_counter = 1
    
    for xml_file in tqdm(xml_files, desc="Processing"):
        try:
            tree = ET.parse(xml_file)
            name_node = tree.getroot().find('.//meta/task/name')
            if name_node is None: continue
            target_filename = name_node.text + ".mp4"
        except: continue

        if target_filename not in video_files_map: continue
        
        # 데이터 추출
        segments = parse_xml_and_generate_segments(xml_file, video_files_map[target_filename])
        if not segments: continue
        X_data, y_data = extract_keypoints(video_files_map[target_filename], segments, model)
        
        # 버퍼에 추가
        if X_data:
            all_X_buffer.extend(X_data)
            all_y_buffer.extend(y_data)
            
        # ★ 메모리 관리: 버퍼가 꽉 차면 저장하고 비움 ★
        if len(all_X_buffer) >= CHUNK_SIZE:
            save_chunk(all_X_buffer, all_y_buffer, chunk_counter)
            all_X_buffer = [] # 버퍼 초기화
            all_y_buffer = []
            chunk_counter += 1
            
    # 남은 데이터 저장
    if len(all_X_buffer) > 0:
        save_chunk(all_X_buffer, all_y_buffer, chunk_counter)

    print("\n✅ 모든 처리가 완료되었습니다.")
    print(f"📁 결과 파일들은 '{SAVE_PATH}' 폴더에 분할 저장되었습니다.")

if __name__ == "__main__":
    main()