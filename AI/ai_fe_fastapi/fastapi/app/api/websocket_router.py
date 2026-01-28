"""
WebSocket 프레임 수신 라우터

AI Viewer에서 전송한 프레임을 수신하고 처리합니다.
"""
import json
import time
import logging
import cv2
import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.frame_processor import process_frame, get_buffer_stats

logger = logging.getLogger(__name__)
router = APIRouter()

# 활성 WebSocket 연결 관리
_active_connections: dict = {}

# ============================================================
# AI 모델 초기화 (OpenCV 내장 ML 모델)
# ============================================================
logger.info("[AI] OpenCV 기반 AI 모델 초기화 중...")

# 1. HOG + SVM 사람 감지기 (Dalal & Triggs, CVPR 2005)
_hog_detector = cv2.HOGDescriptor()
_hog_detector.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# 2. Haar Cascade 얼굴 감지기
_face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

logger.info("[AI] 모델 로드 완료: HOG Person Detector + Haar Face Detector")

# AI 분석 상태 관리
_ai_frame_counts: dict = {}      # session_id -> 프레임 카운터
_prev_gray_frames: dict = {}     # session_id -> 이전 그레이 프레임 (모션 감지용)
_AI_PROCESS_INTERVAL = 10        # 10프레임마다 AI 분석 (~1초 간격)


def run_ai_analysis(image: np.ndarray, session_id: str) -> dict:
    """
    OpenCV 기반 AI 분석 파이프라인

    1) HOG + SVM 사람 감지
    2) Haar Cascade 얼굴 감지
    3) 프레임 간 모션 감지 (absdiff)

    Args:
        image: OpenCV BGR 이미지 (numpy array)
        session_id: 세션 ID

    Returns:
        분석 결과 딕셔너리
    """
    t_start = time.time()
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # --- 1. HOG 사람 감지 ---
    # 속도를 위해 축소 후 감지
    small = cv2.resize(image, (320, 240))
    rects, weights = _hog_detector.detectMultiScale(
        small, winStride=(8, 8), padding=(4, 4), scale=1.05
    )
    person_count = len(rects)
    person_confidences = [round(float(wt), 2) for wt in weights] if len(weights) > 0 else []

    # --- 2. 얼굴 감지 ---
    faces = _face_cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
    )
    face_count = len(faces)

    # --- 3. 모션 감지 ---
    motion_pct = 0.0
    motion_level = "N/A"
    if session_id in _prev_gray_frames:
        diff = cv2.absdiff(_prev_gray_frames[session_id], gray)
        _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        motion_pct = round(np.count_nonzero(thresh) / (h * w) * 100, 1)
        motion_level = (
            "HIGH" if motion_pct > 10
            else "MEDIUM" if motion_pct > 3
            else "LOW"
        )
    _prev_gray_frames[session_id] = gray

    elapsed_ms = round((time.time() - t_start) * 1000, 1)

    return {
        "persons": person_count,
        "person_conf": person_confidences,
        "faces": face_count,
        "motion_pct": motion_pct,
        "motion_level": motion_level,
        "inference_ms": elapsed_ms,
    }


@router.websocket("/ws/frame")
async def websocket_frame_endpoint(websocket: WebSocket):
    """
    Step 2: WebSocket 프레임 수신 엔드포인트

    AI Viewer에서 캡처한 프레임을 실시간으로 수신합니다.

    Expected JSON Format:
    ```json
    {
        "sessionId": "store-123-uuid",
        "cameraRole": "KIOSK" | "MAIN_HALL",
        "timestamp": 1706284800000,
        "image": "data:image/jpeg;base64,/9j/4AAQ..."
    }
    ```

    Flow:
    1. WebSocket 연결 수락 (Accept)
    2. JSON 데이터 수신
    3. cameraRole과 image(Base64) 파싱
    4. Base64 -> OpenCV 이미지 변환
    5. 카메라별 처리 함수 호출
    6. 프레임 버퍼에 저장
    7. N프레임마다 AI 분석 실행 및 결과 출력
    """
    await websocket.accept()
    client_id = id(websocket)
    _active_connections[client_id] = websocket

    logger.info(f"[WebSocket] 연결 수락: client_id={client_id}")

    try:
        while True:
            # JSON 데이터 수신
            data = await websocket.receive_text()

            try:
                # JSON 파싱
                frame_data = json.loads(data)

                # 프레임 처리 (파싱 -> 변환 -> 라우팅)
                result = process_frame(frame_data)

                if result is None:
                    # 처리 실패 시 에러 응답
                    await websocket.send_json({
                        "status": "error",
                        "message": "Frame processing failed"
                    })
                else:
                    # === AI 분석 파이프라인 ===
                    sid = result.session_id
                    if sid not in _ai_frame_counts:
                        _ai_frame_counts[sid] = 0
                    _ai_frame_counts[sid] += 1

                    if _ai_frame_counts[sid] % _AI_PROCESS_INTERVAL == 0:
                        ai = run_ai_analysis(result.image, sid)

                        log_parts = [
                            f"session={sid}",
                            f"사람={ai['persons']}명",
                            f"얼굴={ai['faces']}명",
                            f"모션={ai['motion_pct']}%({ai['motion_level']})",
                            f"추론={ai['inference_ms']}ms",
                        ]
                        if ai["persons"] > 0:
                            log_parts.append(f"신뢰도={ai['person_conf']}")

                        logger.info(f"[AI 분석] {' | '.join(log_parts)}")

            except json.JSONDecodeError as e:
                logger.warning(f"[WebSocket] JSON 파싱 오류: {e}")
                await websocket.send_json({
                    "status": "error",
                    "message": "Invalid JSON format"
                })

    except WebSocketDisconnect:
        logger.info(f"[WebSocket] 연결 종료: client_id={client_id}")
    except Exception as e:
        logger.error(f"[WebSocket] 예외 발생: {e}")
    finally:
        # 연결 제거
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
