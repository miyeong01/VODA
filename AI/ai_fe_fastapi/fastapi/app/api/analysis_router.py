"""
분석 시작/종료 API 라우터

브라우저 세션 관리 및 분석 상태 조회 API를 제공합니다.

Spring Boot에서 호출하는 API 스펙:
{
    "sessionId": "store_105",
    "cameras": ["KIOSK", "MAIN_HALL"]
}
"""
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.services.browser_service import (
    start_browser,
    stop_browser,
    get_active_browsers
)
from app.services.frame_processor import get_buffer_stats, clear_session_buffers

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analysis", tags=["analysis"])


class StartAnalysisRequest(BaseModel):
    """
    분석 시작 요청 모델

    Spring Boot AiAnalysisStartRequest와 동일한 스펙:
    - sessionId: 세션 ID
    - cameras: 카메라 역할 리스트 ["KIOSK", "MAIN_HALL"]
    """
    sessionId: str
    cameras: List[str] = []  # ["KIOSK", "MAIN_HALL"]


class StartAnalysisResponse(BaseModel):
    """분석 시작 응답 모델"""
    success: bool
    sessionId: str
    message: str
    viewerUrl: Optional[str] = None
    cameras: List[str] = []


class StopAnalysisRequest(BaseModel):
    """분석 종료 요청 모델"""
    sessionId: str


@router.post("/start", response_model=StartAnalysisResponse)
async def start_analysis(request: StartAnalysisRequest):
    """
    분석 시작 API

    Spring Boot에서 호출하는 엔드포인트입니다.
    OpenVidu 토큰은 FastAPI에서 직접 발급받습니다.

    Request Body (Spring Boot에서 전송):
    ```json
    {
        "sessionId": "store_105",
        "cameras": ["KIOSK", "MAIN_HALL"]
    }
    ```

    Flow:
    1. OpenVidu API로 토큰 발급
    2. Chrome WebDriver 초기화 (Headless)
    3. AI Viewer 페이지 URL로 이동
    4. 브라우저 인스턴스를 메모리에 저장
    5. AI Viewer가 OpenVidu에 접속하여 스트림 구독
    6. AI Viewer가 프레임을 캡처하여 WebSocket으로 전송 시작
    """
    logger.info(f"[API] 분석 시작 요청: sessionId={request.sessionId}, cameras={request.cameras}")

    result = await start_browser(
        session_id=request.sessionId,
        cameras=request.cameras
    )

    if not result["success"]:
        raise HTTPException(
            status_code=500,
            detail=result["message"]
        )

    return StartAnalysisResponse(
        success=True,
        sessionId=request.sessionId,
        message="Analysis started successfully",
        viewerUrl=result.get("viewer_url"),
        cameras=request.cameras
    )


@router.post("/stop")
async def stop_analysis(request: StopAnalysisRequest):
    """
    분석 종료 API

    실행 중인 브라우저를 종료하고 버퍼를 정리합니다.

    Request Body:
    ```json
    {
        "sessionId": "store_105"
    }
    ```
    """
    logger.info(f"[API] 분석 종료 요청: sessionId={request.sessionId}")

    # 브라우저 종료
    result = stop_browser(request.sessionId)

    # 버퍼 정리
    clear_session_buffers(request.sessionId)

    return {
        "success": result["success"],
        "sessionId": request.sessionId,
        "message": result["message"]
    }


@router.get("/status")
async def get_analysis_status():
    """
    분석 상태 조회 API

    현재 실행 중인 세션 및 프레임 수신 상태를 반환합니다.
    """
    active_browsers = get_active_browsers()
    buffer_stats = get_buffer_stats()

    return {
        "activeSessions": active_browsers,
        "sessionCount": len(active_browsers),
        "bufferStats": buffer_stats
    }


@router.get("/status/{session_id}")
async def get_session_status(session_id: str):
    """
    특정 세션 상태 조회 API
    """
    active_browsers = get_active_browsers()
    buffer_stats = get_buffer_stats()

    is_active = session_id in active_browsers
    session_stats = buffer_stats.get(session_id, {})

    return {
        "sessionId": session_id,
        "isActive": is_active,
        "bufferStats": session_stats
    }
