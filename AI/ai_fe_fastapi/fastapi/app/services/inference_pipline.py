import os
import numpy as np
import cv2
import sys
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.ai_service import TheftDetectionService
from app.services.session_manager import SessionAIState



logger = logging.getLogger(__name__)

# 파일 경로 (maintest_webcam.py 참조) -> 실제 환경에 맞게 절대 경로 확인 필요
ROOT_PATH = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
YOLO_PATH = os.path.join(ROOT_PATH, "ai_model_test", "models", "pretrained", "yolov8n.pt")
TSM_CONFIG = os.path.join(ROOT_PATH, "ai_model_test", "config", "tsm_resnet50_crop_video.py")
TSM_CHECKPOINT = os.path.join(ROOT_PATH, "ai_model_test", "models", "checkpoints", "best_acc_top1_epoch_19.pth")

GLOBAL_AI_SERVICE = None


def initialize_ai_model():
    """서버 시작 시 호출하여 모델 로드"""
    global GLOBAL_AI_SERVICE
    try:
        # 경로설정 생략 (위와 동일하게 작성)
        GLOBAL_AI_SERVICE = TheftDetectionService(YOLO_PATH, TSM_CONFIG, TSM_CHECKPOINT) 
        logger.info("✅ AI 모델 로드 완료")
    except Exception as e:
        logger.error(f"❌ AI 모델 로드 실패: {e}")


def run_ai_pipeline(image: np.ndarray, state: SessionAIState) -> dict:
    """
    단일 프레임에 대한 AI 분석 및 상태 업데이트 수행
    (maintest_webcam.py의 while loop 내부 로직)
    """
    if GLOBAL_AI_SERVICE is None:
        return {"status": "Error", "message": "AI Model not loaded"}


    # 프레임 정보 추출
    h, w = image.shape[:2]
    state.frame_cnt += 1

    # ---------------------------------------------------------
    # [Step] 녹화기 프레임 공급(가장 먼저 수행)
    # ---------------------------------------------------------
    state.clip_recorder.update_frame(image) # 클립 레코더 : 메모리에 항상 최신화
    if state.full_recorder.is_recording:     # 풀 세션 레코더 : 녹화 중이라면 파일에 쓰기, 
        state.full_recorder.write_frame(image)

    
    confidence = 0.0 


    # ---------------------------------------------------------
    # [Step] YOLO 사람 탐지 및 세션 관리
    # ---------------------------------------------------------
    bbox = GLOBAL_AI_SERVICE.detect_person(image)

    if bbox is not None:
        state.person_patience = state.MAX_PATIENCE
        state.is_person_detected = True

        # [Start Logc] 사람이 처음 감지되었고, 녹화 중이 아니라면 > 세션 녹화 시작
        if not state.full_recorder.is_recording:
            state.full_recorder.start_recording(width=w, height=h)

    else:
        # 사람이 안보이는 경우
        if state.person_patience > 0:
            state.person_patience -= 1 
            state.is_person_detected = True
        else:
            state.is_person_detected = False

            # [Stop Logic] 사람이 완전히 사라짐 -> 세션 녹화 종료
            if state.full_recorder.is_recording:
                saved_video, saved_json = state.full_recorder.stop_recording()

                # 상태 초기화(다음 세션을 위해)
                state.frame_buffer.clear()
                state.inference_history.clear()

            
    # ---------------------------------------------------------
    # [Step] AI 버퍼링 및 TSM 추론(사람이 있을때만)
    # ---------------------------------------------------------
    current_alert_url = None    # 이번 프래임에 생성된 알림 영상 URL

    if state.is_person_detected:
        # 원본이미지를 TSM 입력 사이즈(224x224)로 변환 
        resized_frame = cv2.resize(image, (224, 224))
        state.frame_buffer.append(resized_frame)
        
        # bbox도 비율 적용해야함.
        h_orig, w_orig = image.shape[:2]

        if bbox is not None:
            # 비율 계산
            scale_x = 224 / w_orig
            scale_y = 224 / h_orig
            # 좌표 변환
            x1, y1, x2, y2 = bbox
            safe_bbox = [int(x1*scale_x), int(y1*scale_y), int(x2*scale_x), int(y2*scale_y)]
        else:
            safe_bbox = [0, 0, 0, 0]

        state.frame_buffer.append(resized_frame)
        state.bbox_buffer.append(safe_bbox)

        if len(state.frame_buffer) == 8 and state.frame_cnt % 10 == 0:
            # 인덱스 추출
            indices = np.linspace(0, len(state.frame_buffer) - 1, 8, dtype=int)

            input_frames = [state.frame_buffer[i] for i in indices]
            input_bboxes = [state.bbox_buffer[i] for i in indices]

            result = GLOBAL_AI_SERVICE.predict_with_crop(input_frames, input_bboxes)     # TSM 결과

            is_current_theft = (result['label'] == 'Theft' and result['confidence'] > 0.6)
            state.inference_history.append(1 if is_current_theft else 0)

            # [Event_log] 순간적인 도난 의심이 감지되면 메타데이터에 기록
            if is_current_theft:
                state.full_recorder.add_event("theft_suspect", {"confidence": result['confidence']})
    else:
        if state.frame_cnt % 10 == 0:
            state.inference_history.append(0)


    # ---------------------------------------------------------
    # 최종 판단 (Voting) 및 클립 생성
    # ---------------------------------------------------------
    if len(state.inference_history) > 0:
        confidence = sum(state.inference_history) / len(state.inference_history)
        
        if confidence >= state.THEFT_THRESHOLD:
            if not state.is_theft: # 상태가 Normal -> Theft로 바뀌는 순간
                state.full_recorder.add_event("theft_confirmed", {"confidence": confidence})
                
                # [Trigger Alert] ★ 중요: 클립 영상 생성
                clip_path = state.clip_recorder.trigger_alert(state.session_id, event_type="theft")
                if clip_path:
                    # 클라이언트에게 알려줄 URL (S3 업로드 전이라 로컬 경로지만 식별자로 사용)
                    current_alert_url = os.path.basename(clip_path)

            state.is_theft = True
            state.current_status = "THEFT DETECTED"
        else:
            state.is_theft = False
            state.current_status = "Normal"

    return {
        "status": state.current_status,
        "is_theft": state.is_theft,
        "confidence" : round(confidence * 100, 1),
        "alert_video": current_alert_url, # 값이 있으면 프론트에서 알림 띄움
        "person_detected": state.is_person_detected
    }