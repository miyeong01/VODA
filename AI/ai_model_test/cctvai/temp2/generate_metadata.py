import xml.etree.ElementTree as ET
import os
import glob
import csv

def get_frames_with_person(xml_root):
    """
    XML을 분석하여 '사람(신체 관절)'이 등장하는 프레임 번호의 집합(Set)을 반환
    """
    person_frames = set()
    
    # 사람으로 간주할 관절 라벨 키워드 (소문자 기준)
    # XML 예시: "Center head", "Spine naval", "Right hand", "Pelvis" 등
    body_keywords = [
        'head', 'spine', 'neck', 'pelvis', 'shoulder', 
        'elbow', 'hand', 'hip', 'knee', 'foot'
    ]
    
    for track in xml_root.findall(".//track"):
        label = track.get("label", "").lower()
        
        # 1. 라벨이 신체 부위인지 확인 (theft_start, object_article 등 제외)
        if any(keyword in label for keyword in body_keywords):
            # 2. 해당 트랙의 모든 포인트(프레임) 수집
            for point in track.findall("./points"):
                frame = int(point.get("frame"))
                person_frames.add(frame)
            # box 태그로 되어있는 경우도 대비 (일부 데이터셋 호환성)
            for box in track.findall("./box"):
                frame = int(box.get("frame"))
                person_frames.add(frame)
                
    return person_frames

def parse_xml_data(xml_path):
    """
    절도 구간 정보와 사람이 있는 프레임 정보를 모두 반환
    """
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # 1. 절도 구간 추출 (이전과 동일)
        starts = []
        ends = []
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
        theft_events = []
        for s in starts:
            valid_ends = [e for e in ends if e > s]
            if valid_ends:
                theft_events.append((s, valid_ends[0]))
        
        # 2. 전체 프레임 수
        size_node = root.find(".//task/size")
        total_frames = int(size_node.text) if size_node is not None else 0
        
        # 3. [NEW] 사람이 존재하는 프레임 집합 추출
        person_frame_set = get_frames_with_person(root)
        
        del tree, root
        return theft_events, person_frame_set, total_frames

    except Exception as e:
        print(f"[Error] {xml_path}: {e}")
        return [], set(), 0

def generate_filtered_dataset_csv(data_root_dir, output_csv):
    xml_files = glob.glob(os.path.join(data_root_dir, "*.xml"))
    print(f"Total XML files: {len(xml_files)}")
    
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["video_path", "start_frame", "end_frame", "label"])
        
        cnt_theft = 0
        cnt_normal = 0
        cnt_skipped = 0 # 사람이 없어서 버려진 정상 구간 수
        
        for idx, xml_file in enumerate(xml_files):
            if idx % 50 == 0: print(f"Processing {idx}...")
            
            video_path = xml_file.replace(".xml", ".mp4")
            # if not os.path.exists(video_path): continue
            
            theft_events, person_frames, total_frames = parse_xml_data(xml_file)
            if total_frames == 0: continue
            
            # 1. 절도(Theft) 저장
            for s, e in theft_events:
                writer.writerow([video_path, s, e, 1])
                cnt_theft += 1
            
            # 2. 정상(Normal) 저장 (필터링 적용)
            # 절도 구간 마킹
            theft_mask = set()
            for s, e in theft_events:
                for frame in range(s, e + 1):
                    theft_mask.add(frame)
            
            step = 30        # 샘플링 간격
            clip_len = 32    # 클립 길이
            
            for i in range(0, total_frames - clip_len, step):
                clip_range = range(i, i + clip_len)
                
                # 조건 A: 절도 구간과 겹치면 안 됨
                is_overlap = any(f in theft_mask for f in clip_range)
                if is_overlap: continue
                
                # 조건 B: [NEW] 구간 내에 사람이 충분히 등장해야 함
                # 예: 32프레임 중 16프레임(50%) 이상 사람 관절이 찍혀있어야 함
                person_presence_count = sum(1 for f in clip_range if f in person_frames)
                threshold = clip_len * 0.5 
                
                if person_presence_count >= threshold:
                    writer.writerow([video_path, i, i + clip_len, 0])
                    cnt_normal += 1
                else:
                    cnt_skipped += 1

    print(f"Done! Saved to {output_csv}")
    print(f"Theft Samples: {cnt_theft}")
    print(f"Normal Samples (With Person): {cnt_normal}")
    print(f"Skipped Empty Samples: {cnt_skipped}")



if __name__ == "__main__":
    # 데이터 폴더 경로를 여기에 입력하세요
    DATA_DIR = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Training\02.라벨링데이터\TL_03.이상행동_12.절도" 
    OUTPUT_CSV = "./temp2/filtered_dataset_training.csv"
    generate_filtered_dataset_csv(DATA_DIR, OUTPUT_CSV)