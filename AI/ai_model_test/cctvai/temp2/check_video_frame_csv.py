import cv2
import os
import pandas as pd
import numpy as np
from pathlib import Path


def play_single_clip(video_path, start_frame, end_frame, label, current_idx, total_count):
    """
    하나의 클립을 재생하고 사용자의 키 입력을 반환하는 함수
    Return: 'next', 'prev', 'quit', 'replay'
    """

    video_path = Path(str(video_path).replace("02.라벨링데이터", "01.원천데이터"))
    video_path = Path(str(video_path).replace("TL_03.이상행동_12.절도", "TS_03.이상행동_12.절도"))

    if not video_path.exists():
        print(f"파일 없음: {video_path}")
        print(f"디버깅용(repr): {repr(video_path)}")
        return 'next' # 파일 없으면 다음으로

    cap = cv2.VideoCapture(str(video_path))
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
            if not ret: break # 영상 끝

            # --- 정보 시각화 ---
            # 1. 상태바 배경
            h, w = frame.shape[:2]
            cv2.rectangle(frame, (0, 0), (w, 120), (0, 0, 0), -1)

            # 2. 텍스트 정보
            label_str = "THEFT (Action)" if label == 1 else "NORMAL (Idle)"
            color = (0, 0, 255) if label == 1 else (0, 255, 0)
            
            # 진행 상황 (예: 5/1000)
            cv2.putText(frame, f"Clip: {current_idx + 1}/{total_count}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            # 라벨 및 프레임 정보
            cv2.putText(frame, f"[{label_str}] Frame: {current_pos} ~ {end_frame}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            # 파일 경로 (파일명만)
            cv2.putText(frame, f"File: {os.path.basename(video_path)}", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # 컨트롤 가이드
            guide = "[N]ext | [B]ack | [R]eplay | [Space]Pause | [Q]uit"
            cv2.putText(frame, guide, (20, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            cv2.imshow("Dataset Reviewer", frame)
            current_pos += 1
        
        # --- 키 입력 처리 ---
        key = cv2.waitKey(delay) & 0xFF

        if key == ord('q'): # 종료
            cap.release()
            return 'quit'
        elif key == ord('n'): # 다음 영상
            cap.release()
            return 'next'
        elif key == ord('b'): # 이전 영상
            cap.release()
            return 'prev'
        elif key == ord('r'): # 다시 보기 (Replay)
            cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
            current_pos = start_frame
        elif key == ord(' '): # 일시 정지
            paused = not paused
            # 일시정지 상태에서도 키 입력 받기 위해 무한 대기
            while paused:
                key2 = cv2.waitKey(100) & 0xFF
                if key2 == ord(' '): paused = False
                elif key2 == ord('q'): 
                    cap.release()
                    return 'quit'
                elif key2 in [ord('n'), ord('b'), ord('r')]:
                    paused = False
                    # 키 입력을 위로 전달하기 위해 재귀 대신 플래그 처리 필요하지만
                    # 여기선 간단히 break 후 루프 다시 돌면서 처리
                    break 

    cap.release()
    return 'next' # 끝까지 다 보면 다음으로

def verify_csv_dataset(csv_path):
    # 1. CSV 로드
    if not os.path.exists(csv_path):
        print("CSV 파일을 찾을 수 없습니다.")
        return

    print(f"CSV 로딩 중: {csv_path}")
    df = pd.read_csv(csv_path)
    total_count = len(df)
    print(f"총 {total_count}개의 클립을 확인합니다.")
    print("------------------------------------------------")
    print("단축키 설명:")
    print("  [N] : 다음 영상 (Next)")
    print("  [B] : 이전 영상 (Back)")
    print("  [R] : 현재 영상 다시보기 (Replay)")
    print("  [Space] : 일시정지/재생")
    print("  [Q] : 프로그램 종료")
    print("------------------------------------------------")

    idx = 0
    while 0 <= idx < total_count:
        row = df.iloc[idx]

        video_path = str(row['video_path']).strip()
        video_path = Path(video_path)
        start_f = int(row['start_frame'])
        end_f = int(row['end_frame'])
        label = int(row['label'])

        # 플레이어 실행 및 결과 받기
        action = play_single_clip(video_path, start_f, end_f, label, idx, total_count)

        if action == 'quit':
            print("검증을 종료합니다.")
            break
        elif action == 'prev':
            idx = max(0, idx - 1) # 인덱스 감소 (0보다 작아지지 않게)
        elif action == 'next':
            idx += 1 # 인덱스 증가
        # 'replay'나 영상이 끝난 경우는 자동으로 루프가 돌면서 idx가 그대로거나 증가하는 로직 필요
        # 위 play_single_clip은 영상이 끝나면 'next'를 반환하도록 되어 있음.
        
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # 생성된 CSV 경로를 입력하세요
    TARGET_CSV = "./train_list_hybrid.csv" 
    
    verify_csv_dataset(TARGET_CSV)