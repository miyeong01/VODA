"""
WebSocket 프레임 수신 라우터

AI Viewer에서 전송한 프레임을 수신하고 AI 모델(YOLO + TSM)로 추론합니다.
추론 결과(scores, probs)를 터미널에 출력합니다.
"""
import os
import sys
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.frame_processor import process_frame, get_buffer_stats
from collections import deque

# ---------------------------------------------------------------------------
# AI 모델 경로 설정
# websocket_router.py 위치: AI/ai_fe_fastapi/fastapi/app/api/websocket_router.py
# AI_ROOT 목표:              AI/
# ---------------------------------------------------------------------------
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_AI_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(_CURRENT_DIR)))))

YOLO_PATH = os.path.join(_AI_ROOT, "ai_model_test", "models", "pretrained", "yolov8n.pt")
TSM_CONFIG = os.path.join(_AI_ROOT, "ai_model_test", "config", "tsm_resnet50_crop_video.py")
TSM_CHECKPOINT = os.path.join(_AI_ROOT, "ai_model_test", "models", "checkpoints", "best_acc_top1_epoch_19.pth")

logger = logging.getLogger(__name__)
router = APIRouter()

# 활성 WebSocket 연결 관리
_active_connections: dict = {}

# AI 서비스 싱글톤 (lazy init - 첫 연결 시 한 번만 로딩)
_ai_service = None


def _get_ai_service():
    """AI 서비스 싱글톤 반환 (첫 호출 시 모델 로딩)"""
    global _ai_service
    if _ai_service is not None:
        return _ai_service

    # 디바이스 자동 감지
    import torch
    if torch.cuda.is_available():
        device = 'cuda:0'
    elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
        device = 'mps'
    else:
        device = 'cpu'

    print(f"\n{'='*60}")
    print(f"[AI Model] 로딩 시작 (device: {device})")
    print(f"  YOLO   : {YOLO_PATH}")
    print(f"  TSM CFG: {TSM_CONFIG}")
    print(f"  TSM CKP: {TSM_CHECKPOINT}")
    print(f"{'='*60}")

    from app.services.ai_service import TheftDetectionService
    _ai_service = TheftDetectionService(YOLO_PATH, TSM_CONFIG, TSM_CHECKPOINT, device=device)

    print(f"[AI Model] 로딩 완료!\n")
    return _ai_service


@router.websocket("/ws/frame")
async def websocket_frame_endpoint(websocket: WebSocket):
    """
    WebSocket 프레임 수신 + AI 추론 엔드포인트

    Expected JSON Format:
    {
        "sessionId": "store-123-uuid",
        "cameraRole": "KIOSK" | "MAIN_HALL",
        "timestamp": 1706284800000,
        "image": "data:image/jpeg;base64,/9j/4AAQ..."
    }

    Flow:
    1. WebSocket 연결 수락
    2. 프레임 수신 -> Base64 디코딩
    3. YOLO 사람 탐지 (매 프레임)
    4. TSM 행동 인식 (8프레임 슬라이딩 윈도우, 4프레임마다)
    5. scores, probs 터미널 출력
    """
    await websocket.accept()
    client_id = id(websocket)
    _active_connections[client_id] = websocket
    logger.info(f"[WebSocket] 연결 수락: client_id={client_id}")

    # AI 서비스 로딩
    try:
        ai_service = _get_ai_service()
        print(f"[WebSocket] client_id={client_id} - AI 서비스 준비 완료")
    except Exception as e:
        print(f"[Error] AI 모델 로드 실패: {e}")
        import traceback
        traceback.print_exc()
        await websocket.close()
        return

    # 실시간 추론용 버퍼 (8프레임 슬라이딩 윈도우)
    frame_buffer = deque(maxlen=8)
    bbox_buffer = deque(maxlen=8)
    frame_cnt = 0

    # 상태 변수
    current_action_label = "Waiting..."
    current_confidence = 0.0
    is_theft_detected = False

    try:
        while True:
            # JSON 데이터 수신
            data = await websocket.receive_text()

            try:
                # JSON 파싱 + 프레임 처리 (Base64 -> OpenCV BGR numpy array)
                frame_data = json.loads(data)
                result = process_frame(frame_data)

                if result is None:
                    continue

                frame = result.image  # OpenCV BGR numpy array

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

                # 매 30프레임마다 YOLO 상태 출력
                if frame_cnt % 30 == 0:
                    print(f"[YOLO] Frame #{frame_cnt} | Person: {is_person_detected}")

                # ---------------------------------------------------------
                # [Step 3] TSM 행동 인식 (8프레임 찼을 때 && 4프레임마다)
                # ---------------------------------------------------------
                if len(frame_buffer) == 8 and frame_cnt % 4 == 0:
                    tsm_result = ai_service.predict_with_crop(
                        list(frame_buffer), list(bbox_buffer)
                    )

                    if tsm_result['status'] == 'success':
                        current_action_label = tsm_result['label']
                        current_confidence = tsm_result['confidence']
                        scores_list = tsm_result.get('scores', [])

                        # ================================================
                        # 터미널에 scores, probs 출력
                        # (ai_service.py 내부의 scores = result[0].pred_score,
                        #  probs = scores.cpu().numpy() 값)
                        # ================================================
                        print(f"\n{'='*60}")
                        print(f"[TSM] Frame #{frame_cnt}")
                        print(f"  scores (probs) : {scores_list}")
                        print(f"  Label          : {current_action_label}")
                        print(f"  Confidence     : {current_confidence:.4f}")
                        print(f"  Person Detected: {is_person_detected}")

                        if current_action_label == 'Theft' and current_confidence > 0.6:
                            is_theft_detected = True
                            print(f"  >>> THEFT DETECTED <<<")
                        else:
                            is_theft_detected = False

                        print(f"{'='*60}")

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
        import traceback
        traceback.print_exc()
    finally:
        if client_id in _active_connections:
            del _active_connections[client_id]
        print(f"[WebSocket] client_id={client_id} 정리 완료 (총 {frame_cnt}프레임 처리)")


@router.websocket("/ws/status")
async def websocket_status_endpoint(websocket: WebSocket):
    """상태 모니터링 WebSocket (테스트/디버깅 용도)"""
    await websocket.accept()

    try:
        while True:
            stats = get_buffer_stats()
            await websocket.send_json({
                "type": "status",
                "data": stats
            })

            import asyncio
            await asyncio.sleep(1)

    except WebSocketDisconnect:
        logger.info("[WebSocket] 상태 모니터링 연결 종료")
    except Exception as e:
        logger.error(f"[WebSocket] 상태 모니터링 오류: {e}")


def get_active_connections_count() -> int:
    """활성 WebSocket 연결 수 반환"""
    return len(_active_connections)
