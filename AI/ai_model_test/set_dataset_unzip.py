import cv2
import os
import zipfile
import tempfile
import shutil
import xml.etree.ElementTree as ET
from tqdm import tqdm

# ==================== [경로 설정 구역] ====================
# 1. 원천 데이터 (ZIP 파일 경로)
# # 예: Training/01.원천데이터/TS_02.구매행동_02.선택_2.zip
# ZIP_FILE_PATH = 'Training/01.원천데이터/TS_02.구매행동_02.선택_2.zip'

# # 2. 라벨링 데이터 (XML이 들어있는 폴더 경로)
# # 예: Training/02.라벨링데이터/TL_02.구매행동_02.선택
# XML_DIR_PATH = 'Training/02.라벨링데이터/TL_02.구매행동_02.선택'

# # 3. 결과 저장 경로
# OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test"
# TARGET_FPS = 10


# =================== test
ZIP_FILE_PATH =r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test\video\C_2_2_4_BU_DYA_08-29_10-41-37_CB_RGB_DF1_M1_F1.zip"
XML_DIR_PATH = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test\xml"
OUTPUT_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\test_result"
TARGET_FPS = 10



# =========================================================

def parse_xml_select_points(xml_content):
    """
    XML 문자열을 파싱하여 select_start ~ select_end 구간을 반환
    """
    try:
        root = ET.fromstring(xml_content)
        start_frames = []
        end_frames = []
        
        for track in root.findall('.//track'):
            label = track.get('label')
            if label == 'select_start':
                for item in track:
                    if item.get('outside') == '0':
                        start_frames.append(int(item.get('frame')))
            elif label == 'select_end':
                for item in track:
                    if item.get('outside') == '0':
                        end_frames.append(int(item.get('frame')))
        
        start_frames.sort()
        end_frames.sort()
        
        segments = []
        count = min(len(start_frames), len(end_frames))
        for i in range(count):
            s = start_frames[i]
            e = end_frames[i]
            if s < e:
                segments.append((s, e))
        
        return segments
    except Exception as e:
        print(f"XML Parsing Error: {e}")
        return []

def process_matching_structure():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # XML 폴더가 실제로 있는지 확인
    if not os.path.exists(XML_DIR_PATH):
        print(f"오류: 라벨링 데이터 폴더를 찾을 수 없습니다 -> {XML_DIR_PATH}")
        return

    with zipfile.ZipFile(ZIP_FILE_PATH, 'r') as z:
        all_files = z.namelist()
        # ZIP 내부는 폴더 구조가 있을 수 있으므로 .mp4만 필터링
        video_files = [f for f in all_files if f.endswith(('.mp4', '.avi')) and not f.startswith('__MACOSX')]
        
        print(f"ZIP 내 영상 개수: {len(video_files)}개 | XML 검색 경로: {XML_DIR_PATH}")

        for video_path_in_zip in tqdm(video_files):
            temp_path = None
            try:
                # 1. 파일명 추출 (경로 제외, 확장자 제외)
                # 예: a/b/c/VIDEO_01.mp4 -> VIDEO_01
                file_basename = os.path.basename(video_path_in_zip)
                name_only, ext_only = os.path.splitext(file_basename)
                
                # 2. 외부 폴더에서 대응되는 XML 파일 찾기
                target_xml_name = name_only + ".xml"
                target_xml_path = os.path.join(XML_DIR_PATH, target_xml_name)
                
                if not os.path.exists(target_xml_path):
                    # print(f"Skip: XML 없음 -> {target_xml_name}")
                    continue

                # 3. XML 읽기 (로컬 파일 읽기)
                with open(target_xml_path, 'r', encoding='utf-8') as f:
                    xml_content = f.read()
                
                segments = parse_xml_select_points(xml_content)
                if not segments:
                    continue

                # 4. [OOM 방지] ZIP에서 영상 스트리밍으로 임시 저장
                with z.open(video_path_in_zip) as source_file:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                        shutil.copyfileobj(source_file, tmp_file)
                        temp_path = tmp_file.name
                
                # 5. OpenCV 영상 처리 (크롭 및 저장)
                cap = cv2.VideoCapture(temp_path)
                if not cap.isOpened():
                    if temp_path: os.remove(temp_path)
                    continue

                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                
                for idx, (start_f, end_f) in enumerate(segments):
                    if start_f >= total_frames: continue
                    if end_f >= total_frames: end_f = total_frames - 1
                    
                    # 저장 파일명: 원래이름_clip1.mp4
                    save_filename = f"{name_only}_clip{idx+1}{ext_only}"
                    save_path = os.path.join(OUTPUT_DIR, save_filename)
                    
                    cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
                    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    out = cv2.VideoWriter(save_path, fourcc, TARGET_FPS, (w, h))

                    curr = start_f
                    while curr <= end_f:
                        ret, frame = cap.read()
                        if not ret: break
                        out.write(frame)
                        curr += 1
                    out.release()

                cap.release()

            except Exception as e:
                print(f"Error processing {video_path_in_zip}: {e}")
            
            finally:
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except PermissionError:
                        pass

if __name__ == "__main__":
    process_matching_structure()