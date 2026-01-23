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
VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\video"
XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\xml"
OUTPUT_CSV = "train_list_with_box.csv" # 파일명 변경
CLIP_LEN = 32           # 학습 클립 길이 (프레임)
STRIDE = 32             # 정상 구간 샘플링 간격

def get_theft_intervals_from_xml(xml_path):
    """ XML을 파싱하여 절도(Theft) 구간 리스트 반환 (기존 로직 유지) """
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
                node = track.find("box") or track.find("points")
                if node is not None: ends.append(int(node.get("frame")))
        
        starts.sort()
        ends.sort()
        
        intervals = []
        for s in starts:
            valid_ends = [e for e in ends if e > s]
            if valid_ends:
                intervals.append((s, valid_ends[0]))
            else:
                intervals.append((s, s + 90))
        return intervals
    except Exception as e:
        print(f"[XML Error] {os.path.basename(xml_path)}: {e}")
        return []

def get_aggregated_box_from_xml(xml_path, frame_idx):
    """
    [추가] XML의 해당 프레임에 있는 모든 신체 부위 좌표를 통합하여
    사람 전체 박스(min_x, min_y, max_x, max_y)를 반환
    """
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        x_coords, y_coords = [], []
        
        # 신체 부위 키워드
        body_keywords = ['head', 'spine', 'neck', 'pelvis', 'shoulder', 'elbow', 'hand', 'hip', 'knee', 'foot']

        for track in root.findall(".//track"):
            label = track.get("label", "").lower()
            
            # 신체 부위 또는 절도 관련 트랙 확인
            if any(k in label for k in body_keywords) or "theft" in label:
                # 해당 프레임의 좌표 찾기
                for child in list(track):
                    if str(child.get("frame")) == str(frame_idx):
                        # points="x,y,x,y" 파싱
                        if child.get("points"):
                            pts = [float(v) for v in child.get("points").split(',')]
                            x_coords.extend(pts[0::2])
                            y_coords.extend(pts[1::2])
                        # box (xtl, ytl, xbr, ybr) 파싱
                        elif child.get("xtl"):
                            x_coords.append(float(child.get("xtl")))
                            x_coords.append(float(child.get("xbr")))
                            y_coords.append(float(child.get("ytl")))
                            y_coords.append(float(child.get("ybr")))
        
        if not x_coords: return None
        
        # 좌표 정수로 변환
        return [int(min(x_coords)), int(min(y_coords)), int(max(x_coords)), int(max(y_coords))]
    except:
        return None

def get_box_from_yolo(cap, model, frame_idx):
    """
    [추가] YOLO를 사용해 특정 프레임의 사람 박스 추출
    """
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    if not ret: return None
    
    results = model(frame, verbose=False, classes=[0]) # 0: person
    if results[0].boxes:
        # 가장 신뢰도 높은(첫번째) 박스 반환
        box = results[0].boxes.xyxy[0].cpu().numpy().astype(int)
        return box.tolist() # [x1, y1, x2, y2]
    return None

def scan_person_intervals_yolo(cap, model, step=5):
    """ YOLO로 사람이 등장하는 프레임 집합 반환 (cap 객체 재사용) """
    person_frames = set()
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    for f_idx in range(0, total_frames, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ret, frame = cap.read()
        if not ret: break
        
        results = model(frame, verbose=False, classes=[0])
        if results[0].boxes:
            for i in range(f_idx, min(f_idx + step, total_frames)):
                person_frames.add(i)
                
    return person_frames, total_frames

def main():
    print("Loading YOLO model...")
    model = YOLO("yolov8n.pt")
    
    xml_files = glob.glob(os.path.join(XML_ROOT, "*.xml"))
    print(f"Found {len(xml_files)} XML files.")

    # [수정] box 컬럼 추가
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8', buffering=1) as f:
        fieldnames = ['video_path', 'start_frame', 'end_frame', 'label', 'box']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        cnt_theft = 0
        cnt_normal = 0
    
        for xml_file in tqdm(xml_files):
            # 1. 경로 매칭
            filename_only = os.path.splitext(os.path.basename(xml_file))[0]
            video_path = None
            for ext in [".mp4", ".MP4", ".avi"]:
                candidate_path = os.path.join(VIDEO_ROOT, filename_only + ext)
                if os.path.exists(candidate_path):
                    video_path = candidate_path
                    break
            
            if not video_path: continue
            
            # 영상 객체 열기 (YOLO 및 박스 추출용)
            cap = cv2.VideoCapture(video_path)
            
            # --- [Step 1] 절도 데이터 (Label 1) ---
            theft_intervals = get_theft_intervals_from_xml(xml_file)
            theft_mask = set()
            
            for s, e in theft_intervals:
                # [박스 추출] XML에서 시작 프레임(s) 기준 통합 박스 가져오기
                box = get_aggregated_box_from_xml(xml_file, s)
                if box is None: box = [] # 박스 없으면 빈 리스트

                writer.writerow({
                    'video_path': video_path,
                    'start_frame': s,
                    'end_frame': e,
                    'label': 1,
                    'box': box # [x1, y1, x2, y2]
                })
                cnt_theft += 1
                for f in range(s, e + 1): theft_mask.add(f)
                
            # --- [Step 2] 정상 데이터 (Label 0) ---
            # YOLO 스캔 (전체 프레임 중 사람이 있는 곳 파악)
            person_frames, total_frames = scan_person_intervals_yolo(cap, model, step=10)
            
            if total_frames > 0:
                normal_frames = person_frames - theft_mask
                
                for i in range(0, total_frames - CLIP_LEN, STRIDE):
                    clip_range = range(i, i + CLIP_LEN)
                    
                    if any(f in theft_mask for f in clip_range): continue
                    
                    valid_count = sum(1 for f in clip_range if f in normal_frames)
                    if valid_count >= (CLIP_LEN * 0.8):
                        # [박스 추출] YOLO로 시작 프레임(i) 기준 박스 가져오기
                        box = get_box_from_yolo(cap, model, i)
                        if box is None: box = []

                        writer.writerow({
                            'video_path': video_path,
                            'start_frame': i,
                            'end_frame': i + CLIP_LEN,
                            'label': 0,
                            'box': box
                        })
                        cnt_normal += 1
            
            cap.release()
    
    print(f"\nSaved to {OUTPUT_CSV}")
    print(f"Total: Theft {cnt_theft}, Normal {cnt_normal}")

if __name__ == "__main__":
    main()