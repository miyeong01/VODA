import os
import numpy as np
import cv2
import sys
import logging
import time
import asyncio  # [NEW] 비동기 API 호출용

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.ai_service import TheftDetectionService
from app.services.session_manager import SessionAIState
from app.services.backend_api import notify_video_start  # [NEW] Backend API
from app.services.visualization_utils import (
    display_yolo_detection,
    display_tsm_input_frames,
    close_all_windows
)



logger = logging.getLogger(__name__)

# ==========================================
# 디버그 시각화 설정 (개발: True, 배포: False)
# ==========================================
DEBUG_VISUALIZATION = True  # ← 여기를 True/False로 변경하여 시각화 ON/OFF

# 파일 경로 (maintest_webcam.py 참조) -> 실제 환경에 맞게 절대 경로 확인 필요
env_root = os.getenv("PROJECT_ROOT")
if env_root:
    ROOT_PATH = env_root
else:
    ROOT_PATH = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
YOLO_PATH = os.path.join(ROOT_PATH, "ai_model_test", "models", "pretrained", "yolov8n.pt")
TSM_CONFIG = os.path.join(ROOT_PATH, "ai_model_test", "config", "tsm_resnet50_crop_video.py")
TSM_CHECKPOINT = os.path.join(ROOT_PATH, "ai_model_test", "models", "checkpoints", "best_acc_top1_epoch_19.pth")
# TSM_CHECKPOINT = os.path.join(ROOT_PATH, "ai_model_test", "models", "checkpoints", "best_stop_video_model.pth")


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

    # ---------------------------------------------------------
    # [FIX] 프레임 입력 속도에 맞춰 FPS 설정 (배속 문제 해결)
    # ---------------------------------------------------------
    # WebSocket으로 들어오는 프레임이 10fps이므로 고정값 사용
    measured_fps = 10.0

    # 프레임 정보 추출
    h, w = image.shape[:2]
    state.frame_cnt += 1

    # ---------------------------------------------------------
    # [Step] 녹화기 프레임 공급(가장 먼저 수행)
    # ---------------------------------------------------------
    state.clip_recorder.update_frame(image)    # [Recording] 프레임 기록
    if state.full_recorder.is_recording:     # 풀 세션 레코더 : 녹화 중이라면 파일에 쓰기, 
        state.full_recorder.write_frame(image)
     
    confidence = 0.0 


    # ---------------------------------------------------------
    # [Step] YOLO 사람 탐지 및 세션 관리
    # ---------------------------------------------------------
    bbox = GLOBAL_AI_SERVICE.detect_person(image)

    h_orig, w_orig = image.shape[:2]
    if bbox is not None:
        x1, y1, x2, y2 = bbox
        x1 = max(0, min(x1, w_orig))
        y1 = max(0, min(y1, h_orig))
        x2 = max(0, min(x2, w_orig))
        y2 = max(0, min(y2, h_orig))
        valid_bbox = [x1, y1, x2, y2]

        state.person_patience = state.MAX_PATIENCE
        state.is_person_detected = True

        # [DEBUG] YOLO 바운딩 박스 실시간 표시
        if DEBUG_VISUALIZATION:
            display_yolo_detection(image, valid_bbox, f"YOLO - {state.session_id}")

        # [Start Logc] 사람이 처음 감지되었고, 녹화 중이 아니라면 > 세션 녹화 시작
        if not state.full_recorder.is_recording:
            # API 호출을 먼저 수행
            video_id = None
            
            # ==========================================
            # [NEW] Backend API: 영상 시작 알림
            # ==========================================
            try:
                video_id = asyncio.run(notify_video_start(
                    session_id=state.session_id,
                    camera_role=state.camera_role
                ))
                
                if video_id:
                    state.current_video_id = video_id
                    logger.info(f"✅ [CACHE] videoId={video_id} cached for session={state.session_id}")
                else:
                    logger.warning(f"⚠️ [API] Failed to get videoId for session={state.session_id}")
            except Exception as e:
                logger.error(f"❌ [API] notify_video_start failed: {e}")
            
            # 녹화 시작 (video_id 전달)
            state.full_recorder.start_recording(
                width=w_orig,
                height=h_orig,
                fps=measured_fps,
                video_id=video_id
            )

    else:
        valid_bbox = None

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
                

                # [DEBUG] 시각화 윈도우 정리
                if DEBUG_VISUALIZATION:
                    close_all_windows()

                # [NEW] 다음 손님을 위한 새 Recorder 즉시 생성
                from app.services.recording_service import FullSessionRecorder
                state.full_recorder = FullSessionRecorder(state.session_id)
                logger.info(f"✅ [Recorder] 다음 손님을 위한 새 Recorder 준비 완료")


    # ---------------------------------------------------------
    # [Step] 전처리(Crop & Resize) 후 버퍼링
    # ---------------------------------------------------------
    if state.is_person_detected:
        # 1. Crop 수행
        if valid_bbox is not None:
            x1, y1, x2, y2 = valid_bbox
            # 박스 크기가 유효한 경우에만 자름
            if x2 > x1 and y2 > y1:
                crop_img = image[y1:y2, x1:x2]
            else:
                crop_img = image # 예외 시 원본 사용
        else:
            # YOLO가 놓쳤지만 patience로 버티는 중 -> 원본 전체 사용 (혹은 이전 bbox 사용 가능)
            crop_img = state.frame_buffer[-1] if len(state.frame_buffer) > 0 else image 

        # 2. Resize (224x224) - 모델 입력 규격에 맞춤
        # 여기서 줄여서 버퍼에 넣으므로 메모리 효율 + 학습 데이터 정합성 확보
        final_input = cv2.resize(crop_img, (224, 224))
        
        state.frame_buffer.append(final_input)
        
        # 참고: 이제 버퍼에 이미 Crop된 이미지가 있으므로 bbox_buffer는 추론 단계에서 필요 없을 수 있으나,
        # 코드 호환성을 위해 더미값이라도 넣어둡니다.
        state.bbox_buffer.append(valid_bbox if valid_bbox is not None else [0,0,0,0])



    # ---------------------------------------------------------
    # [Step] 결제 진행 중 AI 차단 (절도 탐지만 차단)
    # ---------------------------------------------------------
    # sessionId로 직접 조회 (client_id가 달라도 같은 sessionId면 동일한 플래그)
    from app.services.session_manager import session_manager
    if session_manager.get_payment_status(state.session_id):
        # 결제 중에는 TSM 추론을 건너뜀 (사람 감지 및 녹화는 계속 진행)
        return {
            "is_theft": False,
            "status": "Skipped (Payment in progress)",
            "confidence": 0.0,
            "person_detected": state.is_person_detected
        }

    # ---------------------------------------------------------
    # [Step] TSM 추론 (입력: 이미 Crop된 224 이미지들)
    # ---------------------------------------------------------
    # 150장 중 8장 샘플링
    if len(state.frame_buffer) >= 30 and state.frame_cnt % 5 == 0:
        indices = np.linspace(0, len(state.frame_buffer) - 1, 8, dtype=int)
        
        # 이미 224x224로 Crop된 이미지들을 꺼냄
        input_frames = [state.frame_buffer[i] for i in indices]
        
        # [DEBUG] TSM 입력 프레임 실시간 표시
        if DEBUG_VISUALIZATION:
            display_tsm_input_frames(input_frames, f"TSM Input - {state.session_id}")
        
        # AI 서비스 호출
        result = GLOBAL_AI_SERVICE.predict_pre_cropped(input_frames)

        # [Step] 도난 판단 및 기록, TSM 모델의 결과에 따라서 최종 결과(is_current_theft)를 판단
        # [FIX] 오탐율 감소: 확률 임계값 상향 (0.75 → 0.85)
        is_current_theft = (result['label'] == 'Theft' and result['confidence'] > state.SINGLE_FRAME_THRESHOLD)
        state.inference_history.append(1 if is_current_theft else 0)

        # [Event_log] 순간적인 도난 의심이 감지되면 메타데이터에 기록
        if is_current_theft:
            state.full_recorder.add_event("theft_suspect", {"confidence": result['confidence']})

        logger.info(f"[AI Result] {result['label']} {result['confidence']}")

    else:
        if state.frame_cnt % 5 == 0:
            state.inference_history.append(0)


    # ---------------------------------------------------------
    # 최종 판단 (Voting) 및 클립 생성
    # ---------------------------------------------------------
    current_alert_url = None    # 이번 프래임에 생성된 알림 영상 URL

    if len(state.inference_history) >= 10:
        confidence = sum(state.inference_history) / len(state.inference_history)
        
        if confidence >= state.THEFT_THRESHOLD:
            # [FIX] 오탐율 감소: 쿨다운 체크 (마지막 알림 후 30초 이내면 스킵)
            current_time = time.time()
            time_since_last_alert = current_time - state.last_alert_time
            
            if not state.is_theft and time_since_last_alert > 30:  # 30초 쿨다운
                # 상태가 Normal -> Theft로 바뀌는 순간 + 쿨다운 통과
                state.full_recorder.add_event("theft_confirmed", {"confidence": confidence})
                state.last_alert_time = current_time  # 쿨다운 타이머 갱신
                
                # [Trigger Alert] ★ 중요: 클립 영상 생성
                if state.full_recorder.video_id:
                    clip_path = state.clip_recorder.trigger_alert(
                        state.session_id, 
                        state.full_recorder.video_id,
                        event_type="theft",
                        state=state
                    )
                    if clip_path:
                        # 클라이언트에게 알려줄 URL (S3 업로드 전이라 로컬 경로지만 식별자로 사용)
                        current_alert_url = os.path.basename(clip_path)
                        logger.info(f"✅ [ALERT] Theft detected! Cooldown reset. Next alert available in 30s.")
                else:
                    logger.warning(f"⚠️ [Clip] videoId가 없어 절도 클립 생성 생략")
            elif time_since_last_alert <= 30:
                logger.debug(f"⏳ [Cooldown] Theft detected but cooldown active ({30 - time_since_last_alert:.1f}s remaining)")

            state.is_theft = True
            state.current_status = "THEFT DETECTED"
        else:
            state.is_theft = False
            state.current_status = "Normal"

    return {
        "status": state.current_status,
        "is_theft": state.is_theft,
        "confidence" : round(confidence * 100, 1),
        "alert_video" : current_alert_url, # 값이 있으면 프론트에서 알림 띄움
        "person_detected" : state.is_person_detected
    }