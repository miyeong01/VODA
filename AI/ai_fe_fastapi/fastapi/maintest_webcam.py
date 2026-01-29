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
    VIDEO_SOURCE = 1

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


    # [설정 1] YOLO 깜빡임 보정용 변수
    person_patience = 0
    MAX_PATIENCE = 30  # YOLO가 놓쳐도 30프레임(약 1초)은 사람이 있다고 가정, 추후 입력 프래임을 기준으로 변경 필요

    # [설정 2] TSM 결과 투표용 변수 (Sliding Window)
    # 최근 10번의 추론 결과를 저장 (1 = Theft, 0 = Normal)
    inference_history = deque(maxlen=10) 
    THEFT_THRESHOLD = 0.6 # 60% 이상이어야 진짜 도난

    # 최종 판단 상태
    final_theft_decision = False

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

            if bbox is not None:
                # 사람이 감지되면 patience 초기화
                person_patience = MAX_PATIENCE
                is_person_detected = True
            else:
                # 사람이 안 보이면 patience 감소
                if person_patience > 0:
                    person_patience -= 1
                    is_person_detected = True
                else:
                    is_person_detected = False  # 진짜 사람이 없는 상태

            # ---------------------------------------------------------
            # [Step 2] 버퍼 업데이트, 최신화를 해줘야 함.
            # ---------------------------------------------------------
            frame_buffer.append(frame)
            bbox_buffer.append(bbox)
            frame_cnt += 1

            # ---------------------------------------------------------
            # [Step 3] TSM 행동 인식 (사람이 탐지 되었을 때 && 8프레임 찼을 때 && 4프레임마다)
            # ---------------------------------------------------------
            if is_person_detected and len(frame_buffer) == 8 and frame_cnt % 4 == 0:
                # 버퍼 스냅샷을 떠서 AI 서비스에 전달 (list 변환)
                result = ai_service.predict_with_crop(list(frame_buffer), list(bbox_buffer))
                
                print(result)

                is_current_theft = False    # 한 프래임의 판단 결과
                if result['status'] == 'success':
                    if result['label'] == 'Theft' and result['confidence'] > 0.6:
                        is_current_theft = True

                # 투표용 히스토리에 추가
                inference_history.append(1 if is_current_theft else 0)

            elif not is_person_detected and frame_cnt % 4 == 0:
                # 사람이 없는 경우 정상으로 채워서 도난 확률을 희석
                inference_history.append(0) 

            # ---------------------------------------------------------
            # [Step 4] 최종 의사결정
            # ---------------------------------------------------------
            if len(inference_history) > 0:
                # 최근 N번 중 도난 비율 계산
                theft_ratio = sum(inference_history) / len(inference_history)

                #  기준(60%) 이상이면 진짜 이상현상으로 판단
                if theft_ratio >= THEFT_THRESHOLD:
                    final_theft_decision = True
                    decision_text = f"Theft Detected! ({theft_ratio*100:.0f}%)"
                    color = (0, 0, 255) # Red
                else:
                    final_theft_decision = False
                    decision_text = f"Normal ({theft_ratio*100:.0f}%)"
                    color = (0, 255, 0) # Green
            else:
                decision_text = "Initializing..."
                color = (255, 255, 0)

            # ---------------------------------------------------------
            # [Step 5] 녹화 서비스에 상황 전달 (핵심!)
            # ---------------------------------------------------------
            #  - yolo_detected: 입장/퇴장 관리용
            #  - tsm_detected: 절도 클립 저장용
            recorder.process_frame(frame, is_person_detected, final_theft_decision)

            # ---------------------------------------------------------
            # [Step 6] 결과 시각화 (화면에 그리기)
            # ---------------------------------------------------------
            if bbox is not None: # 실제 박스는 감지될 때만 그림
                x1, y1, x2, y2 = bbox
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # 상태바 출력
            cv2.rectangle(frame, (0, 0), (400, 40), color, -1)
            cv2.putText(frame, decision_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # 인내심 게이지 출력 (디버깅용)
            if person_patience > 0 and bbox is None:
                 cv2.putText(frame, f"Lost Tracking... Patience: {person_patience}", (10, 70), 
                             cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            cv2.imshow("Robust AI System", frame)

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