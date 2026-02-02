"""
WebSocket 프레임 수신 라우터

AI Viewer에서 전송한 프레임을 수신하고 처리합니다.
"""
import asyncio
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.utils import base64_to_cv2
from app.services.session_manager import session_manager
from app.services.inference_pipline import run_ai_pipeline, initialize_ai_model
from app.services.product_pipeline import run_product_pipeline

router = APIRouter()
logger = logging.getLogger(__name__)

# 라우터 로드시 모델 초기화 시도
if __name__ != "__main__":
    initialize_ai_model()


# =================================================================
# Frame 처리 엔드포인트
# =================================================================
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

    # 카메라별 세션 관리를 위한 맵
    camera_sessions = {}  # {camera_role: SessionAIState}

    logger.info(f"[WebSocket] 연결 수락: client_id={client_id}")

    try:
        while True:
            # JSON 데이터 수신
            data = await websocket.receive_text()

            try:
                # JSON 파싱
                frame_data = json.loads(data)
                
                # cameraRole 추출 (필수)
                camera_role = frame_data.get("cameraRole", "UNKNOWN")
                
                if camera_role == "UNKNOWN":
                    logger.warning(f"[WebSocket] cameraRole이 없는 프레임 수신: client_id={client_id}")
                
                # 해당 카메라의 세션 가져오기 또는 생성
                if camera_role not in camera_sessions:
                    current_state = session_manager.add_session(client_id, camera_role)
                    camera_sessions[camera_role] = current_state
                    logger.info(f"[WebSocket] 새 카메라 세션 생성: client_id={client_id}, camera={camera_role}")
                else:
                    current_state = camera_sessions[camera_role]
                
                # 첫 번째 프레임에서 실제 sessionId 업데이트
                if frame_data.get("sessionId"):
                    current_state.session_id = frame_data.get("sessionId")
                # image 디코딩
                image = base64_to_cv2(frame_data.get("image"))
                if image is None:
                    continue
                
                # 카메라 역할 확인
                # camera_role = frame_data.get("cameraRole", "MAIN_HALL")  # 기본값: MAIN_HALL

                # AI 파이프라인 실행 - 카메라 역할에 따라 분기
                loop = asyncio.get_event_loop()

                if camera_role == "MAIN_HALL":
                    # 도난 감지 파이프라인
                    ai_result = await loop.run_in_executor(
                        None, run_ai_pipeline, image, current_state
                    )
                    
                    # [NEW] 미결제 클립 레코더에 프레임 전달
                    if current_state.kiosk_clip_recorders.get("MAIN_HALL"):
                        recorder = current_state.kiosk_clip_recorders["MAIN_HALL"]
                        if recorder.is_recording:
                            recorder.write_frame(image)
                    
                    # ⭐ AI 모델 초기화 실패 시 안전 처리
                    if ai_result.get("status") == "Error":
                        response = {
                            "sessionId": current_state.session_id,
                            "cameraRole": camera_role,
                            "timestamp": frame_data.get("timestamp"),
                            "status": "Error",
                            "message": ai_result.get("message", "AI Model not loaded"),
                            "isTheft": False,
                            "confidence": 0.0,
                            "personDetected": False
                        }
                    else:
                        response = {
                            "sessionId": current_state.session_id,
                            "cameraRole": camera_role,
                            "timestamp": frame_data.get("timestamp"),
                            "status": ai_result.get("status", "Unknown"),
                            "isTheft": ai_result.get("is_theft", False),
                            "confidence": ai_result.get("confidence", 0.0),
                            "personDetected": ai_result.get("person_detected", False)
                        }

                elif camera_role == "KIOSK":
                    # KIOSK 카메라: 상품 인식용 프레임 저장
                    # latest_kiosk_frame 업데이트 (API에서 사용)
                    current_state.latest_kiosk_frame = image
                    # 프레임 수신 시간 기록
                    import time
                    current_state.frame_timestamp = time.monotonic()
                    
                    # [NEW] 미결제 클립 레코더에 프레임 전달
                    if current_state.kiosk_clip_recorders.get("KIOSK"):
                        recorder = current_state.kiosk_clip_recorders["KIOSK"]
                        if recorder.is_recording:
                            recorder.write_frame(image)
                    
                    # KIOSK는 실시간 응답 불필요 (상품 인식은 API로 처리)
                    response = {
                        "sessionId": current_state.session_id,
                        "cameraRole": camera_role,
                        "timestamp": frame_data.get("timestamp"),
                        "status": "FrameReceived",
                        "message": "KIOSK frame stored for product detection"
                    }

                else:

                    # UNKNOWN 카메라 - 경고 로그 및 기본 응답
                    logger.warning(f"[WebSocket] 알 수 없는 cameraRole: {camera_role}")
                    response = {
                        "sessionId": current_state.session_id,
                        "cameraRole": camera_role,
                        "timestamp": frame_data.get("timestamp"),
                        "status": "Error",
                        "message": f"Unknown camera role: {camera_role}"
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
        # 모든 카메라 세션 제거
        session_manager.remove_session(client_id)
        # camera_sessions 딕셔너리 정리 (메모리 누수 방지)
        camera_sessions.clear()
        logger.info(f"[WebSocket] 모든 세션 정리 완료: client_id={client_id}")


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
            stats = session_manager.get_all_session_stats()
            active_count = session_manager.get_active_count()

            await websocket.send_json({
                "type": "status",
                "data": stats,
                "count" : active_count
            })

            # 1초 대기
            await asyncio.sleep(1)

    except WebSocketDisconnect:
        logger.info("[WebSocket] 상태 모니터링 연결 종료")
    except Exception as e:
        logger.error(f"[WebSocket] 상태 모니터링 오류: {e}")