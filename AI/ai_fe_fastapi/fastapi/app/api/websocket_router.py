"""
WebSocket 프레임 수신 라우터

AI Viewer에서 전송한 프레임을 수신하고 처리합니다.
"""
import asyncio
import json
import time
import logging
import cv2
import sys
import os
import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.frame_processor import process_frame, get_buffer_stats



# ============================================================
# 수정사항들
# ============================================================
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.ai_service import TheftDetectionService
from app.services.recording_service import SmartRecorderService

logger = logging.getLogger(__name__)
router = APIRouter()




# ============================================================
# AI 모델 초기화 (TSM + yolov8n)
# ============================================================
logger.info("[AI] OpenCV 기반 AI 모델 초기화 중...")

ROOT_PATH = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
print(ROOT_PATH)

# 파일 경로 (maintest_webcam.py 참조) -> 실제 환경에 맞게 절대 경로 확인 필요
YOLO_PATH = os.path.join(ROOT_PATH, "ai_model_test", "models", "pretrained", "yolov8n.pt")
TSM_CONFIG = os.path.join(ROOT_PATH, "ai_model_test", "config", "tsm_resnet50_crop_video.py")
TSM_CHECKPOINT = os.path.join(ROOT_PATH, "ai_model_test", "models", "checkpoints", "best_acc_top1_epoch_19.pth")


try:
    logger.info("[AI] TheftDetectionService 모델 로드 중...")
    GLOBAL_AI_SERVICE = TheftDetectionService(YOLO_PATH, TSM_CONFIG, TSM_CHECKPOINT)
    logger.info("[AI] TheftDetectionService 모델 로드 완료")
except Exception as e:
    logger.info(f" [AI] 모델 로드 실패: {e}")
    GLOBAL_AI_SERVICE = None





# ====================================================
# [Helper] 유틸리티 함수
# ====================================================
import base64


def base64_to_cv2(base64_string: str) -> np.ndarray:
    """Base64 문자열을 OpenCV 이미지로 변환"""
    try:
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]
        image_bytes = base64.b64decode(base64_string)
        np_array = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)
        return image
    except Exception as e:
        logger.error(f"이미지 디코딩 실패: {e}")
        return None




# ====================================================
# [Class] 세션별 상태 관리 (SessionAIState)
# ====================================================
from collections import deque

class SessionAIState:
    """
    각 WebSocket 연결(CCTV/키오스크)마다 독립적으로 유지해야 하는 상태값들
    (maintest_webcam.py의 전역 변수들을 여기로 캡슐화)
    """
    def __init__(self, session_id: str):
        self.session_id = session_id
        
        # 1. 버퍼 (8프레임 슬라이딩 윈도우)
        self.frame_buffer = deque(maxlen=8)
        self.bbox_buffer = deque(maxlen=8)
        self.frame_cnt = 0
        
        # 2. YOLO 깜빡임 보정 설정
        self.person_patience = 0
        self.MAX_PATIENCE = 30 
        self.is_person_detected = False

        # 3. TSM 결과 투표용 (Sliding Window)
        self.inference_history = deque(maxlen=10)
        self.THEFT_THRESHOLD = 0.6
        
        # 4. 최종 상태 및 녹화 서비스
        self.current_status = "Initializing"
        self.is_theft = False
        
        # 세션별 녹화 서비스 (저장 경로 분리)
        save_dir = os.path.join("result_recordings", session_id)
        self.recorder = SmartRecorderService(save_dir=save_dir)


# 활성 WebSocket 연결 관리
_active_connections: dict = {}


# AI 분석 상태 관리
_ai_frame_counts: dict = {}      # session_id -> 프레임 카운터
_prev_gray_frames: dict = {}     # session_id -> 이전 그레이 프레임 (모션 감지용)
_AI_PROCESS_INTERVAL = 10        # 10프레임마다 AI 분석 (~1초 간격)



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




@router.websocket("/ws/frame")
async def websocket_frame_endpoint(websocket: WebSocket):
    """
    Step 2: 실시간 AI 분석 WebSocket 엔드포인트

    AI Viewer(Client)에서 전송한 프레임을 수신하고, 
    서버의 AI 파이프라인(YOLO + TSM)을 통해 도난/이상 행동을 분석합니다.

    [핵심 로직]
    1. **세션 격리 (Session Isolation)**: 연결된 클라이언트마다 `SessionAIState`를 생성하여 버퍼와 상태를 독립적으로 관리합니다.
    2. **비동기 처리 (Non-blocking)**: CPU/GPU 연산이 무거운 AI 추론 로직을 `run_in_executor`로 실행하여 WebSocket 통신이 끊기지 않도록 처리합니다.

    Expected JSON Format:
    ```json
    {
        "sessionId": "store-123-uuid",
        "timestamp": 1706284800000,
        "image": "data:image/jpeg;base64,/9j/4AAQ..."
    }
    ```

    Flow:
    1. **Connection**: WebSocket 연결 수락 및 고유 세션 상태(`SessionAIState`) 초기화
    2. **Receive**: JSON 데이터 수신 (Base64 이미지 포함)
    3. **Preprocessing**: Base64 문자열 -> OpenCV 이미지(Numpy) 변환
    4. **AI Inference (Async)**: 
       - 별도 스레드풀에서 `run_ai_pipeline` 실행
       - YOLO(사람 감지) -> Frame Buffer(저장) -> TSM(행동 인식) -> Voting(결과 판단)
    5. **Response**: 분석 결과(도난 여부, 신뢰도, 상태 메시지)를 클라이언트로 JSON 전송
    """
    await websocket.accept()
    client_id = id(websocket)

    # 세션 상태 생성
    current_state = SessionAIState(session_id=f"temp_{client_id}")
    _active_connections[client_id] = websocket

    logger.info(f"[WebSocket] 연결 수락: client_id={client_id}")

    try:
        while True:
            # JSON 데이터 수신
            data = await websocket.receive_text()

            try:
                # JSON 파싱
                frame_data = json.loads(data)

                # image 디코딩
                image = base64_to_cv2(frame_data.get("image"))
                if image is None:
                    continue


                # AI 파이프라인 실행(비동기 래핑), gpu 사용해야함.
                loop = asyncio.get_event_loop()
                ai_result = await loop.run_in_executor(None, run_ai_pipeline, image, current_state)

                # 결과 전송
                response = {
                    "sessionId": current_state.session_id,
                    "timestamp": frame_data.get("timestamp"),
                    "status": ai_result["status"],
                    "isTheft": ai_result["is_theft"],
                    "confidence": ai_result["confidence"],
                    # 필요하다면 박스 좌표도 리턴
                    # "bbox": list(current_state.bbox_buffer[-1]) if current_state.bbox_buffer[-1] is not None else []
                }
                
                await websocket.send_json(response)

            except json.JSONDecodeError:
                continue
            except Exception as e:
                logger.error(f"[Frame Error] {e}")
                # 에러 발생 시에도 연결 유지 시도

    except WebSocketDisconnect:
        logger.info(f"[WebSocket] 연결 종료: client_id={client_id}")
    except Exception as e:
        logger.error(f"[WebSocket] 치명적 오류: {e}")
    finally:
        if client_id in _active_connections:
            del _active_connections[client_id]


@router.websocket("/ws/status")
async def websocket_status_endpoint(websocket: WebSocket):
    """
    상태 모니터링 WebSocket

    실시간으로 프레임 수신 상태를 스트리밍합니다.
    (테스트/디버깅 용도)
    """
    await websocket.accept()

    try:
        while True:
            # 버퍼 상태 전송
            stats = get_buffer_stats()
            await websocket.send_json({
                "type": "status",
                "data": stats
            })

            # 1초 대기
            import asyncio
            await asyncio.sleep(1)

    except WebSocketDisconnect:
        logger.info("[WebSocket] 상태 모니터링 연결 종료")
    except Exception as e:
        logger.error(f"[WebSocket] 상태 모니터링 오류: {e}")


def get_active_connections_count() -> int:
    """활성 WebSocket 연결 수 반환"""
    return len(_active_connections)
