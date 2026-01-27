"""
WebSocket 프레임 수신 라우터

AI Viewer에서 전송한 프레임을 수신하고 처리합니다.
"""
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.frame_processor import process_frame, get_buffer_stats

logger = logging.getLogger(__name__)
router = APIRouter()

# 활성 WebSocket 연결 관리
_active_connections: dict = {}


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
                    # 성공 응답 (선택적 - 클라이언트가 확인 필요 시)
                    # 매 프레임마다 응답하면 부하가 크므로 생략 가능
                    pass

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
