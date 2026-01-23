import os
import glob
import cv2
import numpy as np
import xml.etree.ElementTree as ET
from ultralytics import YOLO
from tqdm import tqdm
import random

# ================= [설정 구간] =================
# 1. 경로 설정 (본인의 환경에 맞게 수정하세요)
# VIDEO_ROOT = "./dataset/videos"   # MP4 파일이 있는 최상위 폴더
VIDEO_ROOT = r"G:/내 드라이브/SSAFY_PJT_VODA/dataset/238-2.실내(편의점, 매장) 사람 이상행동 데이터/01-1.정식개방데이터/Test"
# XML_ROOT = "./dataset/labels"     # XML 파일이 있는 최상위 폴더
XML_ROOT = r"G:/내 드라이브/SSAFY_PJT_VODA/dataset/238-2.실내(편의점, 매장) 사람 이상행동 데이터/01-1.정식개방데이터/Test"
SAVE_PATH = "./processed_data"    # 결과(.npy) 저장할 폴더

# 2. 모델 및 데이터 설정
MODEL_NAME = 'yolo11s-pose.pt'    # YOLOv11 Small Pose 모델
SEQUENCE_LENGTH = 30              # LSTM 입력 시퀀스 길이 (30프레임 = 약 1초)
TARGET_SIZE = 640                 # YOLO 입력 이미지 크기
CONF_THRESHOLD = 0.5              # 사람 감지 임계값

# 3. 클래스 정의 (0:일반, 1:절도, 2:파손)
CLASS_MAP = {
    'normal': 0,
    'theft': 1,
    'broken': 2
}

# ================= [1. XML 파싱 및 구간 추출 함수] =================

def parse_xml_info(xml_path):
    """
    XML 파일을 읽어 행동 구간(Event)과 일반 구간(Normal) 정보를 추출합니다.
    """
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # 1. 영상 파일명 추출 (XML 내부 메타데이터 활용)
        # 보통 <meta><task><name>에 확장자 없이 파일명만 있는 경우가 많음
        file_name_node = root.find('.//meta/task/name')
        if file_name_node is None:
            return None, []
        video_filename = file_name_node.text + ".mp4" # 확장자 .mp4 가정
        
        # 영상 전체 길이 (Normal 구간 계산용)
        stop_frame_node = root.find('.//meta/task/stop_frame')
        total_frames = int(stop_frame_node.text) if stop_frame_node is not None else 3000 # 기본값

        # 2. 이벤트 구간 찾기
        event_segments = []
        abnormal_mask = np.zeros(total_frames + 100, dtype=bool) # 넉넉하게 잡음

        # track 태그 순회
        actions = ['theft', 'broken'] 
        starts = {act: [] for act in actions}
        ends = {act: [] for act in actions}

        for track in root.findall('track'):
            label = track.get('label')
            
            # 절도(theft), 파손(broken) 시작/종료 프레임 수집
            for act in actions:
                if label == f'{act}_start':
                    child = track.find('box') or track.find('points')
                    if child is not None: starts[act].append(int(child.get('frame')))
                
                elif label == f'{act}_end':
                    child = track.find('box') or track.find('points')
                    if child is not None: ends[act].append(int(child.get('frame')))

        # 시작-종료 쌍 매칭 (순서대로 매칭된다고 가정)
        for act in actions:
            s_list = sorted(starts[act])
            e_list = sorted(ends[act])
            
            # 개수가 안 맞으면 최소 개수에 맞춤
            count = min(len(s_list), len(e_list))
            for i in range(count):
                s, e = s_list[i], e_list[i]
                if e > s:
                    event_segments.append({
                        'label': CLASS_MAP[act], 
                        'start': s, 
                        'end': e,
                        'type': 'event'
                    })
                    # 마스크에 이벤트 구간 표시 (Normal 추출 방지용)
                    abnormal_mask[s:e+1] = True

        # 3. 일반(Normal) 구간 자동 생성
        # 전략: 이벤트 구간이 아닌 곳에서, 이벤트 개수만큼 랜덤하게 샘플링
        normal_segments = []
        possible_starts = np.where(abnormal_mask[:total_frames-SEQUENCE_LENGTH] == False)[0]
        
        # 이벤트 개수의 1.5배 만큼 일반 데이터를 뽑음 (데이터 불균형 방지)
        num_normal_to_pick = max(1, int(len(event_segments) * 1.5))
        
        for _ in range(num_normal_to_pick):
            if len(possible_starts) == 0: break
            
            # 랜덤한 시작점 선택
            rand_start = np.random.choice(possible_starts)
            rand_end = rand_start + (SEQUENCE_LENGTH * 2) # 최소 2배 길이만큼 확보
            
            # 선택한 구간이 다른 이벤트와 겹치는지 재확인
            if not np.any(abnormal_mask[rand_start:rand_end]):
                normal_segments.append({
                    'label': CLASS_MAP['normal'],
                    'start': int(rand_start),
                    'end': int(rand_end),
                    'type': 'normal'
                })
                # 중복 추출 방지 마스킹
                abnormal_mask[rand_start:rand_end] = True 
                # 가능한 리스트 업데이트는 비용이 크므로 생략하고 루프 진행

        # 최종 합치기
        return video_filename, event_segments + normal_segments

    except Exception as e:
        print(f"XML Parsing Error ({xml_path}): {e}")
        return None, []

# ================= [2. 영상 처리 및 데이터 변환 함수] =================

def extract_keypoints(video_path, segments, model):
    """
    영상 파일 하나를 열어서, 리스트에 있는 구간(segments)들의 좌표를 추출함
    """
    X_chunk = []
    y_chunk = []
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Cannot open video: {video_path}")
        return [], []

    # 세그먼트를 start 순으로 정렬 (효율적 탐색을 위해)
    segments.sort(key=lambda x: x['start'])

    for seg in segments:
        start_f = seg['start']
        end_f = seg['end']
        label = seg['label']
        
        # 구간 길이가 시퀀스 길이보다 짧으면 스킵
        if (end_f - start_f) < SEQUENCE_LENGTH:
            continue

        # 해당 프레임으로 점프
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
        
        buffer = [] # 프레임 담을 곳
        curr_f = start_f
        
        while curr_f < end_f:
            ret, frame = cap.read()
            if not ret: break
            
            # YOLO 추론
            results = model.predict(frame, conf=CONF_THRESHOLD, verbose=False, imgsz=TARGET_SIZE)
            
            # 좌표 추출
            if len(results[0].keypoints) > 0:
                # 정규화된 좌표 (xyn) 사용 [0~1]
                # (17, 2) -> (34,)
                kpts = results[0].keypoints.xyn.cpu().numpy()[0].flatten()
                buffer.append(kpts)
            else:
                # 사람이 안 보이면 0으로 채움
                buffer.append(np.zeros(34))
            
            curr_f += 1
        
        # Sliding Window로 시퀀스 생성
        # (Buffer Length, 34) -> (N, 30, 34)
        buffer_arr = np.array(buffer)
        if len(buffer_arr) >= SEQUENCE_LENGTH:
            for i in range(len(buffer_arr) - SEQUENCE_LENGTH + 1):
                X_chunk.append(buffer_arr[i : i+SEQUENCE_LENGTH])
                y_chunk.append(label)

    cap.release()
    return X_chunk, y_chunk

# ================= [3. 메인 실행 함수] =================

def main():
    # 0. 저장 폴더 생성
    os.makedirs(SAVE_PATH, exist_ok=True)
    
    # 1. 모델 로드 (YOLOv11 Small)
    print(f"Loading Model: {MODEL_NAME}...")
    model = YOLO(MODEL_NAME)
    
    # 2. XML 파일 리스트업
    # 하위 폴더까지 재귀적으로 검색
    xml_files = glob.glob(os.path.join(XML_ROOT, '**/*.xml'), recursive=True)
    print(f"Found {len(xml_files)} XML files.")
    
    # 영상 파일 경로 맵핑용 (파일명 -> 전체경로)
    video_files_map = {}
    video_files = glob.glob(os.path.join(VIDEO_ROOT, '**/*.mp4'), recursive=True)
    for v in video_files:
        video_files_map[os.path.basename(v)] = v
        
    print(f"Found {len(video_files)} Video files.")

    all_X = []
    all_y = []

    # 3. 데이터셋 처리 시작
    print("Start Processing...")
    
    for xml_file in tqdm(xml_files, desc="Parsing Dataset"):
        # 3-1. XML 파싱하여 필요한 구간 정보 얻기
        target_filename, segments = parse_xml_info(xml_file)
        
        if not target_filename or not segments:
            continue
            
        # 3-2. 실제 영상 파일 경로 찾기
        if target_filename not in video_files_map:
            # 파일명이 다를 경우를 대비한 예외처리 (디버깅용)
            # print(f"Video not found: {target_filename}")
            continue
            
        video_full_path = video_files_map[target_filename]
        
        # 3-3. 영상에서 좌표 추출
        X_data, y_data = extract_keypoints(video_full_path, segments, model)
        
        if len(X_data) > 0:
            all_X.extend(X_data)
            all_y.extend(y_data)

    # 4. 결과 병합 및 저장
    if len(all_X) > 0:
        final_X = np.array(all_X) # (샘플수, 30, 34)
        final_y = np.array(all_y) # (샘플수,)
        
        print("\n" + "="*30)
        print("Data Processing Completed!")
        print(f"Total Samples: {len(final_y)}")
        print(f"X Shape: {final_X.shape}")
        print(f"y Shape: {final_y.shape}")
        print(f"Class Distribution: Normal={np.sum(final_y==0)}, Theft={np.sum(final_y==1)}, Broken={np.sum(final_y==2)}")
        print("="*30)
        
        np.save(os.path.join(SAVE_PATH, 'train_X.npy'), final_X)
        np.save(os.path.join(SAVE_PATH, 'train_y.npy'), final_y)
        print(f"Saved to {SAVE_PATH}")
    else:
        print("No data extracted. Please check the paths and XML content.")

if __name__ == "__main__":
    main()