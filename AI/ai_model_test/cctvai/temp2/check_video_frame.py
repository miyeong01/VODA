import cv2
import os
import time

def view_specific_clip(video_path, start_frame, end_frame, label):
    # 1. 파일 존재 여부 확인
    if not os.path.exists(video_path):
        print(f"[오류] 파일을 찾을 수 없습니다:\n{video_path}")
        return

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("[오류] 영상을 열 수 없습니다.")
        return

    # 2. 총 프레임 수 및 FPS 확인
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0: fps = 30 # 기본값
    
    print(f"--- 검증 시작 ---")
    print(f"영상: {os.path.basename(video_path)}")
    print(f"구간: {start_frame} ~ {end_frame} (총 {end_frame - start_frame} 프레임)")
    print(f"라벨: {label} ({'절도' if label == 1 else '정상'})")
    print("-------------------")
    print("Command: 'q'를 누르면 종료, 'space'를 누르면 일시정지")

    # 3. 시작 프레임으로 이동
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    
    current_frame = start_frame
    paused = False

    while current_frame < end_frame:
        if not paused:
            ret, frame = cap.read()
            if not ret:
                print("[알림] 영상이 끝났거나 읽을 수 없습니다.")
                break
            
            # 4. 정보 시각화 (화면에 프레임 번호 표시)
            text = f"Frame: {current_frame}/{total_frames} | Label: {label}"
            color = (0, 0, 255) if label == 1 else (0, 255, 0) # 절도:빨강, 정상:초록
            
            # 박스 그리기 (텍스트 배경)
            cv2.rectangle(frame, (10, 10), (350, 50), (0, 0, 0), -1)
            cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # 화면 출력
            cv2.imshow("Clip Viewer", frame)
            current_frame += 1
        
        # 5. 키보드 입력 처리
        # fps에 맞춰 대기 (너무 빠르면 숫자를 늘리세요. 예: 50)
        delay = int(1000 / fps) 
        key = cv2.waitKey(delay) & 0xFF
        
        if key == ord('q'): # q: 종료
            break
        elif key == ord(' '): # space: 일시정지 토글
            paused = not paused
            
    cap.release()
    cv2.destroyAllWindows()
    print("검증 종료.")

if __name__ == "__main__":
    # --- [여기에 확인하고 싶은 CSV 내용을 입력하세요] ---
    
    # 예시: 사용자님이 주신 데이터
    target_path = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\C_3_12_1_BU_SMC_08-07_13-30-11_CB_RGB_DF2_M1.mp4"
    target_start = 96
    target_end = 128
    target_label = 0
    
    view_specific_clip(target_path, target_start, target_end, target_label)