import cv2
import os
import pandas as pd
import numpy as np
import ast
import csv  # [추가] 실시간 저장을 위해 사용
from tqdm import tqdm

# --- [설정] ---
INPUT_CSV = "./temp4/train_list_bigbox.csv"
OUTPUT_ROOT = "./temp4/dataset_crops"
OUTPUT_CSV = OUTPUT_ROOT + "/train_list_crops.csv"
RESIZE_SIZE = (224, 224)
NUM_SEGMENTS = 16

def main():
    if not os.path.exists(INPUT_CSV):
        print("CSV 파일이 없습니다.")
        return

    df = pd.read_csv(INPUT_CSV)
    os.makedirs(OUTPUT_ROOT, exist_ok=True)
    
    print(f"총 {len(df)}개의 클립 처리를 시작합니다. (실시간 저장 모드)")

    # [수정 1] CSV 파일을 미리 열어서 헤더(컬럼명)를 먼저 작성
    # 'w' 모드로 열어서 기존 파일이 있으면 초기화 (새로 시작)
    # 만약 이어하기를 원하면 로직을 좀 더 복잡하게 짜야 하지만, 여기선 안전하게 덮어쓰기로 진행
    f = open(OUTPUT_CSV, 'w', newline='', encoding='utf-8')
    writer = csv.writer(f)
    writer.writerow(['clip_path', 'label']) # 헤더 작성

    # 처리된 개수 카운트
    success_count = 0

    for idx, row in tqdm(df.iterrows(), total=len(df)):
        video_path = row['video_path']
        start_f = int(row['start_frame'])
        end_f = int(row['end_frame'])
        label = int(row['label'])
        
        try:
            box = ast.literal_eval(row['box'])
        except:
            box = None
            
        if not os.path.exists(video_path): continue
        if not box: continue

        # 폴더 생성
        clip_folder_name = f"clip_{idx:05d}"
        save_dir = os.path.join(OUTPUT_ROOT, clip_folder_name)
        
        # 이미 변환된 폴더가 있으면 (이어하기 기능)
        # 이미지가 16장 다 있는지 확인
        if os.path.exists(save_dir) and len(os.listdir(save_dir)) == NUM_SEGMENTS:
            # [수정 2] 이미 있으면 바로 CSV에 기록
            writer.writerow([save_dir, label])
            f.flush() # 즉시 디스크에 기록
            success_count += 1
            continue

        os.makedirs(save_dir, exist_ok=True)
        
        cap = cv2.VideoCapture(video_path)
        indices = np.linspace(start_f, end_f - 1, NUM_SEGMENTS, dtype=int)
        
        saved_frames = 0
        for i, f_idx in enumerate(indices):
            cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
            ret, frame = cap.read()
            
            if not ret:
                crop = np.zeros((RESIZE_SIZE[1], RESIZE_SIZE[0], 3), dtype=np.uint8)
            else:
                x1, y1, x2, y2 = map(int, box)
                h, w = frame.shape[:2]
                x1, x2 = np.clip([x1, x2], 0, w)
                y1, y2 = np.clip([y1, y2], 0, h)
                
                if x2 > x1 and y2 > y1:
                    crop = frame[y1:y2, x1:x2]
                    crop = cv2.resize(crop, RESIZE_SIZE)
                else:
                    crop = np.zeros((RESIZE_SIZE[1], RESIZE_SIZE[0], 3), dtype=np.uint8)
            
            cv2.imwrite(os.path.join(save_dir, f"img_{i:02d}.jpg"), crop)
            saved_frames += 1
        
        cap.release()
        
        # [수정 3] 처리가 끝난 즉시 CSV에 한 줄 쓰기
        if saved_frames == NUM_SEGMENTS:
            writer.writerow([save_dir, label])
            # [중요] flush()를 호출해야 버퍼에 머물지 않고 실제 파일에 기록됩니다.
            # (속도가 아주 조금 느려질 수 있지만, 데이터 안전을 위해 필수)
            f.flush() 
            success_count += 1

    f.close() # 파일 닫기
    
    print("\n" + "="*50)
    print("✅ 변환 및 저장이 완료되었습니다!")
    print(f"📁 이미지 폴더: {OUTPUT_ROOT}")
    print(f"📝 생성된 CSV: {OUTPUT_CSV}")
    print(f"📊 성공한 클립: {success_count}개")
    print("="*50)

if __name__ == "__main__":
    main()