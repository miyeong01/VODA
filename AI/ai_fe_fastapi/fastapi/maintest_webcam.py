import cv2
import sys
import os
import time
import asyncio
from collections import deque

# [중요] 프로젝트 루트 경로 설정 (app 모듈을 찾기 위함)
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 우리가 만든 서비스 모듈 임포트
from app.services.ai_service import TheftDetectionService
from app.services.recording_service import SmartRecorderService

async def main():
    # ====================================================
    # ⚙️ [설정] 환경에 맞게 경로를 수정하세요
    # ====================================================
    # 1. 입력 소스 (0: 웹캠, 또는 'video.mp4' 파일 경로)
    VIDEO_SOURCE = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-1.실내(편의점, 매장) 사람 구매행동 데이터\01-1.정식개방데이터\Training\01.원천데이터\TS_02.구매행동_02.선택_2\C_2_2_48_BU_DYB_10-23_14-52-22_CB_RGB_DF1_F3_F3.mp4"
    VIDEO_SOURCE = 0 

    # 2. AI 모델 경로 (실제 파일이 있는 경로로 수정 필수!)
    ROOT_PATH = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    YOLO_PATH = os.path.join(ROOT_PATH, "ai_model_test", "models", "pretrained", "yolov8n.pt")
    TSM_CONFIG = os.path.join(ROOT_PATH, "ai_model_test", "config", "tsm_resnet50_crop_video.py")         # 예: configs/recognition/tsm/tsm_...py
    TSM_CHECKPOINT = os.path.join(ROOT_PATH, "ai_model_test", "models", "checkpoints", "best_acc_top1_epoch_19.pth") # 예: checkpoints/tsm_...pth
    
    # ====================================================

    print("🚀 [System] 시스템 초기화 중...")

    # 1. 서비스 인스턴스 생성
    try:
        # AI 서비스 (YOLO + TSM)
        ai_service = TheftDetectionService(YOLO_PATH, TSM_CONFIG, TSM_CHECKPOINT)
        
        # 녹화 서비스 (버퍼링 + 저장)
        recorder = SmartRecorderService(save_dir="result_recordings")
        print("✅ [System] 모든 서비스 로드 완료!")
        
    except Exception as e:
        print(f"❌ [Error] 모델 로드 실패: {e}")
        print("💡 팁: 경로가 정확한지, 라이브러리가 설치되었는지 확인하세요.")
        return

    # 2. 비디오 소스 열기
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print(f"❌ [Error] 영상을 열 수 없습니다: {VIDEO_SOURCE}")
        return

    # FPS 및 딜레이 설정 (파일 재생 시 속도 조절용)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0: fps = 30
    frame_delay_ms = int(1000 / fps)

    # 3. 실시간 추론용 버퍼 (8프레임 슬라이딩 윈도우)
    frame_buffer = deque(maxlen=8)
    bbox_buffer = deque(maxlen=8)
    
    frame_cnt = 0
    
    # 상태 변수 (시각화용)
    current_action_label = "Analyzing..."
    current_confidence = 0.0
    is_theft_detected = False

    print(f"▶️ 테스트 시작 (Source: {VIDEO_SOURCE}, FPS: {fps})")
    print("종료하려면 'q'를 누르세요.")

    try:
        while True:
            start_time = time.time()
            
            ret, frame = cap.read()
            if not ret:
                print("👋 영상 종료")
                break

            # ---------------------------------------------------------
            # [Step 1] YOLO 사람 탐지 (매 프레임)
            # ---------------------------------------------------------
            bbox = ai_service.detect_person(frame)
            is_person_detected = (bbox is not None)

            # ---------------------------------------------------------
            # [Step 2] 버퍼 업데이트
            # ---------------------------------------------------------
            frame_buffer.append(frame)
            bbox_buffer.append(bbox)
            frame_cnt += 1

            # ---------------------------------------------------------
            # [Step 3] TSM 행동 인식 (8프레임 찼을 때 && 4프레임마다)
            # ---------------------------------------------------------
            if len(frame_buffer) == 8 and frame_cnt % 4 == 0:
                # 버퍼 스냅샷을 떠서 AI 서비스에 전달 (list 변환)
                result = ai_service.predict_with_crop(list(frame_buffer), list(bbox_buffer))
                
                if result['status'] == 'success':
                    current_action_label = result['label']       # 'Normal' or 'Theft'
                    current_confidence = result['confidence']
                    
                    # 절도 판단 (Confidence 0.7 이상일 때만 True로 간주하는 등 튜닝 가능)
                    if current_action_label == 'Theft' and current_confidence > 0.6:
                        is_theft_detected = True
                    else:
                        is_theft_detected = False
            
            # (참고) 4프레임 사이의 공백기에는 이전 상태(is_theft_detected)를 유지함

            # ---------------------------------------------------------
            # [Step 4] 녹화 서비스에 상황 전달 (핵심!)
            # ---------------------------------------------------------
            #  - yolo_detected: 입장/퇴장 관리용
            #  - tsm_detected: 절도 클립 저장용
            recorder.process_frame(frame, is_person_detected, is_theft_detected)

            # ---------------------------------------------------------
            # [Step 5] 결과 시각화 (화면에 그리기)
            # ---------------------------------------------------------
            # 1. 사람 박스 그리기
            if is_person_detected:
                x1, y1, x2, y2 = bbox
                # 절도 감지 시 빨간 박스, 아니면 초록 박스
                color = (0, 0, 255) if is_theft_detected else (0, 255, 0)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, "Person", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            # 2. 상태 텍스트 출력
            status_text = f"Action: {current_action_label} ({current_confidence:.2f})"
            bg_color = (0, 0, 255) if is_theft_detected else (0, 255, 0)
            
            # 텍스트 배경
            cv2.rectangle(frame, (0, 0), (350, 40), bg_color, -1)
            cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

            # 3. 화면 표시
            cv2.imshow("AI Surveillance System", frame)

            # ---------------------------------------------------------
            # [Step 6] 루프 제어
            # ---------------------------------------------------------
            # 'q' 키 종료
            if cv2.waitKey(frame_delay_ms) & 0xFF == ord('q'):
                break
            
            # 비동기 양보
            await asyncio.sleep(0.0001)

    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("🛑 시스템 종료 및 자원 해제")

if __name__ == "__main__":
    asyncio.run(main())