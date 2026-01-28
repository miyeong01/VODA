import os
import numpy as np
import cv2
import sys
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.ai_service import TheftDetectionService
from app.services.recording_service import SmartRecorderService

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

    state.frame_cnt += 1
    
    # ---------------------------------------------------------
    # [Step 1] YOLO 사람 탐지
    # ---------------------------------------------------------
    bbox = GLOBAL_AI_SERVICE.detect_person(image)

    if bbox is not None:
        state.person_patience = state.MAX_PATIENCE
        state.is_person_detected = True
    else:
        if state.person_patience > 0:
            state.person_patience -= 1
            state.is_person_detected = True
        else:
            state.is_person_detected = False

    # ---------------------------------------------------------
    # [Step 2] 버퍼 업데이트
    # ---------------------------------------------------------
    state.frame_buffer.append(image)
    state.bbox_buffer.append(bbox) # bbox가 None이어도 append

    # ---------------------------------------------------------
    # [Step 3] TSM 행동 인식 (조건부 실행)
    # ---------------------------------------------------------
    # 조건: 사람 감지됨 & 버퍼 8개 꽉 참 & 4프레임마다 실행
    if state.is_person_detected and len(state.frame_buffer) == 8 and state.frame_cnt % 4 == 0:
        # list()로 변환하여 전달
        result = GLOBAL_AI_SERVICE.predict_with_crop(list(state.frame_buffer), list(state.bbox_buffer))
        
        is_current_theft = False
        if result['status'] == 'success':
            if result['label'] == 'Theft' and result['confidence'] > 0.6:
                is_current_theft = True
        
        state.inference_history.append(1 if is_current_theft else 0)

    elif not state.is_person_detected and state.frame_cnt % 4 == 0:
        # 사람이 없으면 정상(0)으로 채워서 도난 확률 희석
        state.inference_history.append(0)

    # ---------------------------------------------------------
    # [Step 4] 최종 의사결정 (Voting)
    # ---------------------------------------------------------
    confidence = 0.0
    if len(state.inference_history) > 0:
        confidence = sum(state.inference_history) / len(state.inference_history)
        
        if confidence >= state.THEFT_THRESHOLD:
            state.is_theft = True
            state.current_status = "THEFT DETECTED"
        else:
            state.is_theft = False
            state.current_status = "Normal"
    else:
        state.current_status = "Initializing"

    # ---------------------------------------------------------
    # [Step 5] 녹화 서비스에 상황 전달
    # ---------------------------------------------------------
    # 녹화 서비스 내부에서 '절도' 이벤트 발생 시 파일 저장을 트리거함
    state.recorder.process_frame(image, state.is_person_detected, state.is_theft)

    return {
        "status": state.current_status,
        "is_theft": state.is_theft,
        "confidence": round(confidence * 100, 1),
        "person_detected": state.is_person_detected
    }

