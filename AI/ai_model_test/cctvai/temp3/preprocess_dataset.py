import cv2
import os
import glob
import csv
import numpy as np
import xml.etree.ElementTree as ET
from ultralytics import YOLO
from tqdm import tqdm

# ==============================================================================
# [설정 영역] 사용자 환경에 맞게 경로를 수정하세요.
# ==============================================================================
# 1. XML (라벨링 데이터) 폴더
XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\02.라벨링데이터\TL_03.이상행동_12.절도"

# 2. MP4 (원천 데이터) 폴더
VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_03.이상행동_12.절도"

# 3. 저장할 CSV 파일명
OUTPUT_CSV = "./temp3/train_list_bigbox.csv"

# 4. 학습 관련 설정
CLIP_LEN = 32           # 학습 클립 길이 (프레임)
STRIDE = 32             # 정상 구간 샘플링 간격 (겹치지 않게)
# ==============================================================================

def get_theft_intervals_from_xml(xml_path):
    """ XML을 파싱하여 절도(Theft) 구간 (시작, 끝) 리스트 반환 """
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
                intervals.append((s, s + 90)) # End 없으면 3초(90프레임) 뒤 종료로 간주
        return intervals
    except Exception as e:
        print(f"[XML Error] {os.path.basename(xml_path)}: {e}")
        return []

def get_union_box_from_xml(xml_path, start_f, end_f):
    """
    [절도용] start~end 구간 동안 XML에 기록된 신체/절도 관련 좌표를
    모두 포함하는 '통합 박스(Union Box)' 반환
    """
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        all_x, all_y = [], []
        
        body_keywords = ['head', 'spine', 'neck', 'pelvis', 'shoulder', 'elbow', 'hand', 'hip', 'knee', 'foot']

        for track in root.findall(".//track"):
            label = track.get("label", "").lower()
            if any(k in label for k in body_keywords) or "theft" in label:
                for child in list(track):
                    fr = int(child.get("frame"))
                    if start_f <= fr < end_f:
                        if child.get("points"):
                            pts = [float(v) for v in child.get("points").split(',')]
                            all_x.extend(pts[0::2])
                            all_y.extend(pts[1::2])
                        elif child.get("xtl"):
                            all_x.extend([float(child.get("xtl")), float(child.get("xbr"))])
                            all_y.extend([float(child.get("ytl")), float(child.get("ybr"))])
        
        if not all_x: return None
        return [int(min(all_x)), int(min(all_y)), int(max(all_x)), int(max(all_y))]
    except:
        return None

def get_union_box_from_yolo(cap, model, start_f, end_f, step=4):
    """
    [정상용] start~end 구간 동안 YOLO가 탐지한 사람 박스를
    모두 포함하는 '통합 박스(Union Box)' 반환 (속도를 위해 step 간격 확인)
    """
    all_x, all_y = [], []
    
    for f_idx in range(start_f, end_f, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ret, frame = cap.read()
        if not ret: break
        
        results = model(frame, verbose=False, classes=[0]) # class 0 = Person
        if results[0].boxes:
            # 가장 신뢰도 높은 사람 1명 기준
            box = results[0].boxes.xyxy[0].cpu().numpy() # [x1, y1, x2, y2]
            all_x.extend([box[0], box[2]])
            all_y.extend([box[1], box[3]])
            
    if not all_x: return None
    return [int(min(all_x)), int(min(all_y)), int(max(all_x)), int(max(all_y))]

def scan_person_intervals_yolo(cap, model, step=5):
    """ 영상 전체를 훑으며 사람이 등장하는 프레임 집합(Set) 추출 """
    person_frames = set()
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    for f_idx in range(0, total_frames, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ret, frame = cap.read()
        if not ret: break
        
        results = model(frame, verbose=False, classes=[0])
        if results[0].boxes:
            # step 구간만큼 채우기 (듬성듬성 확인했으므로)
            for i in range(f_idx, min(f_idx + step, total_frames)):
                person_frames.add(i)
                
    return person_frames, total_frames

def main():
    # 1. YOLO 모델 준비
    print("Loading YOLOv8 model...")
    model = YOLO("yolov8n.pt") # 없으면 자동 다운로드됨
    
    # 2. 파일 리스트 확보
    xml_files = glob.glob(os.path.join(XML_ROOT, "*.xml"))
    print(f"Found {len(xml_files)} XML files.")

    # 3. CSV 작성 시작 (메모리 절약을 위해 한 줄씩 씀)
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8', buffering=1) as f:
        fieldnames = ['video_path', 'start_frame', 'end_frame', 'label', 'box']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        cnt_theft = 0
        cnt_normal = 0
    
        for xml_file in tqdm(xml_files, desc="Processing"):
            # --- [A] 영상 파일 매칭 ---
            filename_only = os.path.splitext(os.path.basename(xml_file))[0]
            video_path = None
            
            # VIDEO_ROOT에서 같은 이름의 mp4 찾기
            for ext in [".mp4", ".MP4", ".avi"]:
                candidate = os.path.join(VIDEO_ROOT, filename_only + ext)
                if os.path.exists(candidate):
                    video_path = candidate
                    break
            
            if not video_path:
                continue # 영상 없으면 스킵

            # 영상 객체 열기
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened(): continue

            # --- [B] 절도 데이터 처리 (Label 1) ---
            # 1. XML에서 절도 구간 찾기
            theft_intervals = get_theft_intervals_from_xml(xml_file)
            theft_mask = set() # 정상 데이터와 겹치지 않게 마킹용
            
            for s, e in theft_intervals:
                # 2. 해당 구간 Union Box 계산 (XML 기준)
                box = get_union_box_from_xml(xml_file, s, e)
                if box is None: box = []

                writer.writerow({
                    'video_path': video_path,
                    'start_frame': s,
                    'end_frame': e,
                    'label': 1,
                    'box': box
                })
                cnt_theft += 1
                
                # 마스킹 (절도 구간 프레임 등록)
                for fr in range(s, e + 1): theft_mask.add(fr)
                
            # --- [C] 정상 데이터 처리 (Label 0) ---
            # 1. YOLO로 사람이 있는 구간 스캔
            person_frames, total_frames = scan_person_intervals_yolo(cap, model, step=10)
            
            if total_frames > 0:
                # 순수 정상 프레임 (사람 있음 - 절도 구간)
                normal_frames = person_frames - theft_mask
                
                # Sliding Window로 구간 자르기
                for i in range(0, total_frames - CLIP_LEN, STRIDE):
                    clip_range = range(i, i + CLIP_LEN)
                    
                    # 조건 1: 절도 구간과 1프레임이라도 겹치면 탈락
                    if any(fr in theft_mask for fr in clip_range): continue
                    
                    # 조건 2: 구간 내에 사람이 80% 이상 존재해야 함
                    valid_count = sum(1 for fr in clip_range if fr in normal_frames)
                    if valid_count >= (CLIP_LEN * 0.8):
                        
                        # 2. 해당 구간 Union Box 계산 (YOLO 기준)
                        # (속도를 위해 4프레임 간격으로 샘플링하여 합침)
                        box = get_union_box_from_yolo(cap, model, i, i + CLIP_LEN, step=4)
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
    
    print("\n" + "="*50)
    print(f"✅ 처리가 완료되었습니다!")
    print(f"📁 저장된 파일: {OUTPUT_CSV}")
    print(f"📊 절도(Label 1) 샘플 수: {cnt_theft}")
    print(f"📊 정상(Label 0) 샘플 수: {cnt_normal}")
    print("="*50)

if __name__ == "__main__":
    main()