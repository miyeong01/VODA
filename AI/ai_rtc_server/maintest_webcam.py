import asyncio
import cv2
import sys
import os
import time

# 모듈 경로 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.recording_service import SmartRecorder

async def main():
    # ==========================================
    # [설정] 테스트할 소스를 선택하세요.
    # VIDEO_SOURCE = 0              # 0: 노트북 웹캠
    VIDEO_SOURCE = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\video\C_3_12_1_BU_SMC_08-07_13-30-11_CB_RGB_DF2_M1.mp4"  # 파일 경로: 프로젝트 폴더에 있는 파일명
    # ==========================================

    cap = cv2.VideoCapture(VIDEO_SOURCE)
    
    if not cap.isOpened():
        print(f"에러: 영상 소스({VIDEO_SOURCE})를 열 수 없습니다.")
        return

    # 영상의 원본 FPS 가져오기 (웹캠인 경우 보통 30)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0: fps = 30 # 값을 못 가져오면 기본 30으로 설정
    
    # 프레임 간 대기 시간 계산 (밀리초 단위)
    # 예: 30fps -> 1초/30 = 약 33ms 대기
    frame_delay_ms = int(1000 / fps)

    recorder = SmartRecorder(save_dir="test_recordings")
    
    print(f"=== 테스트 시작 (Source: {VIDEO_SOURCE}, FPS: {fps}) ===")
    print("스페이스바(Space)를 누르고 있으면 '도난 감지'로 인식합니다.")
    print("종료하려면 'q'를 누르세요.")

    try:
        while True:
            # 루프 시작 시간 기록 (FPS 보정용)
            loop_start = time.time()

            ret, frame = cap.read()
            
            # 영상이 끝나면(ret가 False면) 루프 종료
            # (반복 재생하고 싶다면 여기서 cap.set(cv2.CAP_PROP_POS_FRAMES, 0)을 호출)
            if not ret:
                print("영상 재생이 끝났습니다.")
                break
            
            # --- [시뮬레이션 키 입력] ---
            # waitKey에 위에서 계산한 delay를 넣어줘야 실제 속도처럼 재생됨
            key = cv2.waitKey(frame_delay_ms) & 0xFF
            is_theft_detected = (key == 32) # Spacebar code
            
            if is_theft_detected:
                cv2.putText(frame, "THEFT DETECTED!", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            # 레코더 처리
            recorder.process_frame(frame, is_theft_detected)
            
            cv2.imshow("Smart Recording Test", frame)

            if key == ord('q'):
                break
            
            # asyncio sleep은 최소화 (이미 cv2.waitKey에서 대기했으므로)
            await asyncio.sleep(0.0001)

    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    asyncio.run(main())