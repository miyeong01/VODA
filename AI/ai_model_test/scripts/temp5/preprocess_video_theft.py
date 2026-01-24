# 원본의 동영상에서 절도된 부분만 잘라내는 코드

import cv2
import os
import glob
import xml.etree.ElementTree as ET
from tqdm import tqdm

# ==============================================================================
# [설정 영역] 사용자 경로에 맞게 수정하세요.
# ==============================================================================
# 1. 원본 데이터 경로
VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Validation\01.원천데이터\VS_03.이상행동_12.절도"
XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Validation\02.라벨링데이터\VL_03.이상행동_12.절도"

# VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\video"
# XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\xml"

# 2. 결과 저장 경로 (잘라낸 영상이 저장될 폴더)
OUTPUT_ROOT = "./temp5/dataset_clips/validation/theft"
os.makedirs(OUTPUT_ROOT, exist_ok=True)
# ==============================================================================
CLIP_DURATION_SEC = 5

def get_theft_start_frames(xml_path):
    """ 
    XML을 파싱하여 절도 시작(theft_start) 프레임 리스트만 반환 
    (theft_end는 무시함)
    """
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        starts = []

        # XML 파싱
        for track in root.findall(".//track"):
            label = track.get("label")
            
            # 오직 theft_start만 찾음
            if label == "theft_start":
                node = track.find("box") or track.find("points")
                if node is not None:
                    starts.append(int(node.get("frame")))

        starts.sort()
        return starts

    except Exception as e:
        print(f"[XML Parse Error] {os.path.basename(xml_path)}: {e}")
        return []

def save_video_clip(cap, start_f, end_f, output_path):
    """ 비디오의 특정 구간(Start~End)을 저장 """
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') 

    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
    
    current_f = start_f
    # 지정된 끝 프레임까지 저장 (영상 끝에 도달하면 자동 중단)
    while current_f <= end_f:
        ret, frame = cap.read()
        if not ret:
            break
        out.write(frame)
        current_f += 1
        
    out.release()

def main():
    xml_files = glob.glob(os.path.join(XML_ROOT, "*.xml"))
    print(f"📂 발견된 라벨 파일: {len(xml_files)}개")

    count = 0
    
    for xml_file in tqdm(xml_files, desc="Processing Clips"):
        # 1. 파일명 매칭
        filename_only = os.path.splitext(os.path.basename(xml_file))[0]
        video_path = None
        
        for ext in [".mp4", ".MP4", ".avi"]:
            candidate = os.path.join(VIDEO_ROOT, filename_only + ext)
            if os.path.exists(candidate):
                video_path = candidate
                break
        
        if not video_path:
            continue

        # 2. 절도 시작 프레임들 가져오기
        start_frames = get_theft_start_frames(xml_file)
        if not start_frames:
            continue

        # 3. 비디오 열기
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            continue
            
        # 비디오 FPS 확인 (프레임 계산용)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0: fps = 30.0  # 예외처리
        
        # 5초에 해당하는 프레임 수 계산
        duration_frames = int(fps * CLIP_DURATION_SEC)

        # 4. 각 시작점에서 5초씩 자르기
        for idx, start_f in enumerate(start_frames):
            end_f = start_f + duration_frames
            
            # 저장할 파일명: 원본명_시작프레임_5초클립.mp4
            save_name = f"{filename_only}_clip{idx}_{start_f}_{end_f}.mp4"
            save_path = os.path.join(OUTPUT_ROOT, save_name)
            
            save_video_clip(cap, start_f, end_f, save_path)
            count += 1
            
        cap.release()

    print("\n" + "="*50)
    print(f"✅ 작업 완료!")
    print(f"🎥 생성된 클립 수: {count}개")
    print(f"📁 저장 위치: {os.path.abspath(OUTPUT_ROOT)}")
    print("="*50)

if __name__ == "__main__":
    main()