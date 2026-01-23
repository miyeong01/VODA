import cv2
import os
import glob
import csv
import pandas as pd
import numpy as np
import xml.etree.ElementTree as ET
from ultralytics import YOLO
from tqdm import tqdm

# --- [설정] ---
VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_03.이상행동_12.절도"
XML_ROOT =r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\02.라벨링데이터\TL_03.이상행동_12.절도"
OUTPUT_CSV = "train_list_hybrid.csv"
CLIP_LEN = 32           # 학습 클립 길이 (프레임)
STRIDE = 32             # 정상 구간 샘플링 간격 (겹치지 않게 하려면 CLIP_LEN과 동일하게)

def get_theft_intervals_from_xml(xml_path):
    """
    XML을 파싱하여 절도(Theft) 구간 리스트를 반환
    """
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        starts, ends = [], []
        
        for track in root.findall(".//track"):
            label = track.get("label")

            if label == "theft_start":
                node = track.find("box") or track.find("points")
                if node is not None: starts.append(int(node.get("frame")))
            elif label == "theft_end":
                node = track.find("box")
                if node is not None: ends.append(int(node.get("frame")))
        
        starts.sort()
        ends.sort()
        
        intervals = []
        for s in starts:
            valid_ends = [e for e in ends if e > s]
            if valid_ends:
                intervals.append((s, valid_ends[0]))
            else:
                intervals.append((s, s + 90)) # End 없으면 3초 뒤 종료
        return intervals
    except Exception as e:
        print(f"[XML Error] {os.path.basename(xml_path)}: {e}")
        return []

def scan_person_intervals_yolo(video_path, model, step=5):
    """
    YOLO로 영상을 스캔하여 사람이 등장하는 프레임 리스트 반환
    (속도를 위해 step 간격으로 스캔)
    """
    cap = cv2.VideoCapture(video_path)
    person_frames = set()
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # step 간격으로 프레임 검사
    for f_idx in range(0, total_frames, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ret, frame = cap.read()
        if not ret: break
        
        # YOLO 추론 (verbose=False로 로그 끔)
        results = model(frame, verbose=False, classes=[0]) # 0: person
        
        # 사람이 한 명이라도 있으면 기록
        if results[0].boxes:
            # step 간격 사이의 프레임들도 사람이 있다고 가정하고 채움
            for i in range(f_idx, min(f_idx + step, total_frames)):
                if i == 0: continue
                person_frames.add(i)
                
    cap.release()
    return person_frames, total_frames

def main():
    # 1. YOLO 모델 로드 (가벼운 n 모델 사용)
    print("Loading YOLO8 model...")
    model = YOLO("yolov8n.pt")
    
    xml_files = glob.glob(os.path.join(XML_ROOT, "*.xml"))
    print(f"Found {len(xml_files)} XML files.")

    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8', buffering=1) as f:
        fieldnames = ['video_path', 'start_frame', 'end_frame', 'label']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        cnt_theft = 0
        cnt_normal = 0
    
        for xml_file in tqdm(xml_files):
            # --- [경로 매칭 수정 부분] ---
            # 1. XML 파일명(확장자 제외) 추출 (예: C_3_12_..._M1)
            filename_only = os.path.splitext(os.path.basename(xml_file))[0]
            
            video_path = None
            # 2. VIDEO_ROOT 폴더에서 같은 이름의 영상 파일 찾기
            for ext in [".mp4", ".MP4", ".avi"]:
                candidate_path = os.path.join(VIDEO_ROOT, filename_only + ext)
                if os.path.exists(candidate_path):
                    video_path = candidate_path
                    break

            if not video_path:
                # 영상이 없으면 스킵
                continue
        
            # --- [Step 1] 절도 구간 파악 (XML) ---
            theft_intervals = get_theft_intervals_from_xml(xml_file)
            
            # 절도 구간 마스킹 (검색 속도 최적화)
            theft_mask = set()
            for s, e in theft_intervals:
                # CSV에 절도 데이터(Label 1) 추가
                writer.writerow({
                    'video_path': video_path,
                    'start_frame': s,
                    'end_frame': e,
                    'label': 1
                })
                cnt_theft += 1

                for f in range(s, e + 1):
                    theft_mask.add(f)
                
            # --- [Step 2] 사람 등장 구간 파악 (YOLO) ---
            # (절도 구간만 있고 정상 데이터는 없는 경우 대비)
            person_frames, total_frames = scan_person_intervals_yolo(video_path, model, step=10)
            if total_frames == 0:
                continue
        
            # --- [Step 3] 중복 제거 및 정상 구간 추출 ---
            # "사람은 있는데(YOLO)" AND "절도는 아닌(XML)" 구간
            normal_frames = person_frames - theft_mask
        
            # 연속된 구간으로 클립핑 (Sliding Window)
            # 0부터 끝까지 윈도우를 밀면서 확인
            for i in range(0, total_frames - CLIP_LEN, STRIDE):
                clip_range = range(i, i + CLIP_LEN)
                
                # 조건 A: 절도 구간과 1프레임도 겹치면 안 됨
                if any(f in theft_mask for f in clip_range):
                    continue
                
                # 조건 B: 해당 클립의 80% 이상이 '사람 있는 프레임'이어야 함
                # (사람이 잠깐 사라지는 건 괜찮지만, 아예 없는 건 제외)
                valid_count = sum(1 for f in clip_range if f in normal_frames)
                
                if valid_count >= (CLIP_LEN * 0.8):
                    # 조건을 만족하면 정상 데이터(Label 0)로 추가
                    writer.writerow({
                        'video_path': video_path,
                        'start_frame': i,
                        'end_frame': i + CLIP_LEN,
                        'label': 0
                    })
                    cnt_normal += 1
    
    print(f"\nSaved to {OUTPUT_CSV}")
    print(f"Total Processed:")
    print(f" - Theft (Label 1): {cnt_theft}")
    print(f" - Normal (Label 0): {cnt_normal}")


if __name__ == "__main__":
    main()