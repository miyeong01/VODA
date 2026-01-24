import cv2
import os
import glob
import random
import xml.etree.ElementTree as ET
from tqdm import tqdm

# ==============================================================================
# [설정 영역]
# ==============================================================================
# 1. 데이터 경로
VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Validation\01.원천데이터\VS_03.이상행동_12.절도"
XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Validation\02.라벨링데이터\VL_03.이상행동_12.절도"


# VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\video"
# XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\xml"


# 2. 결과 저장 경로
OUTPUT_ROOT = "./temp5/dataset_clips/vaildation/normal"
os.makedirs(OUTPUT_ROOT, exist_ok=True)

# 3. 클립 설정
CLIP_DURATION_SEC = 5   # 5초 길이
STRIDE_SEC = 5          # 후보군 탐색 간격
TARGET_CLIPS_PER_VIDEO = 3  # ⭐ 영상 하나당 최대 저장할 클립 개수
# ==============================================================================

def get_forbidden_intervals(xml_path):
    """ XML을 파싱하여 절도 구간 (Start, End) 리스트 반환 """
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
                intervals.append((s, s + 300))
        
        return intervals
    except Exception as e:
        print(f"[XML Parse Error] {os.path.basename(xml_path)}: {e}")
        return []

def is_overlapping(start_f, end_f, forbidden_intervals):
    """ 현재 구간이 금지(절도) 구간과 겹치는지 확인 """
    for f_start, f_end in forbidden_intervals:
        if max(start_f, f_start) < min(end_f, f_end):
            return True
    return False

def save_video_clip(cap, start_f, end_f, output_path):
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') 

    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
    
    current_f = start_f
    while current_f <= end_f:
        ret, frame = cap.read()
        if not ret: break
        out.write(frame)
        current_f += 1
    out.release()

def main():
    xml_files = glob.glob(os.path.join(XML_ROOT, "*.xml"))
    print(f"📂 발견된 라벨 파일: {len(xml_files)}개")

    total_saved_count = 0
    
    for xml_file in tqdm(xml_files, desc="Processing Normal Clips"):
        # 1. 파일명 매칭
        filename_only = os.path.splitext(os.path.basename(xml_file))[0]
        video_path = None
        for ext in [".mp4", ".MP4", ".avi"]:
            candidate = os.path.join(VIDEO_ROOT, filename_only + ext)
            if os.path.exists(candidate):
                video_path = candidate
                break
        if not video_path: continue

        # 2. 설정 준비
        forbidden_intervals = get_forbidden_intervals(xml_file)
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened(): continue
            
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0: fps = 30.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        clip_len_frames = int(fps * CLIP_DURATION_SEC)
        stride_frames = int(fps * STRIDE_SEC)

        # 3. [변경됨] 모든 가능한 후보 구간(Candidate) 수집
        candidates = []
        curr_start = 0
        
        while curr_start + clip_len_frames < total_frames:
            curr_end = curr_start + clip_len_frames
            
            # 절도 구간과 겹치지 않는 경우만 후보로 등록
            if not is_overlapping(curr_start, curr_end, forbidden_intervals):
                candidates.append((curr_start, curr_end))
            
            curr_start += stride_frames

        # 4. [추가됨] 랜덤 샘플링 (최대 N개)
        if len(candidates) > TARGET_CLIPS_PER_VIDEO:
            selected_intervals = random.sample(candidates, TARGET_CLIPS_PER_VIDEO)
        else:
            selected_intervals = candidates # 후보가 3개보다 적으면 다 씀

        # 보기 좋게 프레임 순서대로 정렬
        selected_intervals.sort()

        # 5. 실제 저장
        for s, e in selected_intervals:
            save_name = f"{filename_only}_normal_{s}_{e}.mp4"
            save_path = os.path.join(OUTPUT_ROOT, save_name)
            save_video_clip(cap, s, e, save_path)
            total_saved_count += 1
            
        cap.release()

    print("\n" + "="*50)
    print(f"✅ 작업 완료!")
    print(f"🎥 생성된 정상 클립 총 개수: {total_saved_count}개")
    print(f"⚙️ 영상당 최대 제한: {TARGET_CLIPS_PER_VIDEO}개")
    print(f"📁 저장 위치: {os.path.abspath(OUTPUT_ROOT)}")
    print("="*50)

if __name__ == "__main__":
    main()