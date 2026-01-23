import cv2
import os
import pandas as pd
import ast  # 문자열로 된 리스트 "[1,2,3,4]"를 실제 리스트 [1,2,3,4]로 변환

def play_clip_with_box(video_path, start_frame, end_frame, label, box_str, current_idx, total_count):
    if not os.path.exists(video_path):
        print(f"[Skip] 파일을 찾을 수 없음: {video_path}")
        return 'next'

    # 박스 문자열 파싱 ("[468, 153, ...]" -> [468, 153, ...])
    try:
        box = ast.literal_eval(box_str)
        if not isinstance(box, list) or len(box) != 4:
            box = None
    except:
        box = None

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return 'next'

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0: fps = 30
    delay = int(1000 / fps)

    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    current_pos = start_frame
    paused = False

    while current_pos < end_frame:
        if not paused:
            ret, frame = cap.read()
            if not ret: break

            # --- 시각화 ---
            # 1. 박스 그리기
            if box:
                x1, y1, x2, y2 = map(int, box)
                
                # 라벨에 따라 색상 변경 (절도: 빨강, 정상: 초록)
                color = (0, 0, 255) if label == 1 else (0, 255, 0)
                
                # 메인 박스
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                # 박스 위 라벨 텍스트
                label_text = "THEFT" if label == 1 else "NORMAL"
                cv2.putText(frame, label_text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            # 2. 정보 표시 (상단 바)
            h, w = frame.shape[:2]
            cv2.rectangle(frame, (0, 0), (w, 80), (0, 0, 0), -1)
            
            info = f"Clip: {current_idx + 1}/{total_count} | Frame: {current_pos}/{end_frame}"
            cv2.putText(frame, info, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            path_info = f"File: {os.path.basename(video_path)}"
            cv2.putText(frame, path_info, (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

            cv2.imshow("Dataset Box Verifier", frame)
            current_pos += 1
        
        # --- 키 입력 ---
        key = cv2.waitKey(delay) & 0xFF
        if key == ord('q'): 
            cap.release()
            return 'quit'
        elif key == ord('n'): 
            cap.release()
            return 'next'
        elif key == ord('b'): 
            cap.release()
            return 'prev'
        elif key == ord(' '): 
            paused = not paused

    cap.release()
    return 'next'

def verify_csv_with_box(csv_path):
    if not os.path.exists(csv_path):
        print("CSV 파일을 찾을 수 없습니다.")
        return

    print(f"CSV 로딩 중... {csv_path}")
    df = pd.read_csv(csv_path)
    total_count = len(df)
    
    print(f"총 {total_count}개의 데이터가 있습니다.")
    print("---------------------------------------")
    print("[N]ext | [B]ack | [Space] Pause | [Q]uit")
    print("---------------------------------------")

    idx = 0
    while 0 <= idx < total_count:
        row = df.iloc[idx]
        
        # CSV 컬럼 읽기
        video_path = row['video_path']
        start_f = int(row['start_frame'])
        end_f = int(row['end_frame'])
        label = int(row['label'])
        box_str = str(row['box']) # "[...]" 문자열

        action = play_clip_with_box(video_path, start_f, end_f, label, box_str, idx, total_count)

        if action == 'quit': break
        elif action == 'prev': idx = max(0, idx - 1)
        elif action == 'next': idx += 1
        
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # 생성된 CSV 파일 경로 입력
    TARGET_CSV = "./temp3/train_list_bigbox.csv" 
    verify_csv_with_box(TARGET_CSV)