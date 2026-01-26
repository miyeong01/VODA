"""
Spring 백엔드 호환 분석 API 라우터

Spring 백엔드의 AiServerService가 호출하는 API 엔드포인트를 구현합니다.

엔드포인트:
- POST /analysis/start - 분석 시작 (세션 연결)
- POST /kiosk/analyze - 상품 인식 (KIOSK 카메라 캡처 분석)
- POST /video/record - 영상 녹화 시작/종료 (MAIN_HALL 카메라)
"""

import asyncio
from datetime import datetime
from typing import Optional, List, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.openvidu_service import get_openvidu_token
from app.services.openvidu_client import OpenViduClient
from app.services.frame_sampler import get_sampler

router = APIRouter()

# ============================================================
# 활성 세션 및 녹화 상태 관리
# ============================================================

# 활성 OpenVidu 클라이언트 (session_id -> OpenViduClient)
active_clients: Dict[str, OpenViduClient] = {}

# 녹화 상태 (session_id -> RecordingState)
class RecordingState:
    def __init__(self, session_id: str, camera_role: str):
        self.session_id = session_id
        self.camera_role = camera_role
        self.started_at = datetime.now()
        self.frames: List = []  # 녹화된 프레임 저장 (필요시)
        self.is_recording = True

recording_states: Dict[str, RecordingState] = {}

# 최근 캡처된 프레임 저장 (상품 분석용)
# session_id -> {camera_role -> frame}
captured_frames: Dict[str, Dict[str, any]] = {}


# ============================================================
# Request/Response 모델 (Spring 백엔드와 호환)
# ============================================================

class AnalysisStartRequest(BaseModel):
    """분석 시작 요청 (Spring AiAnalysisStartRequest와 동일)"""
    sessionId: str = Field(..., description="OpenVidu 세션 ID")
    cameras: List[str] = Field(..., description="카메라 역할 목록 ['KIOSK', 'MAIN_HALL']")


class AnalysisStartResponse(BaseModel):
    """분석 시작 응답"""
    status: str
    message: str
    sessionId: str
    connectedCameras: List[str] = []


class ProductAnalysisRequest(BaseModel):
    """상품 분석 요청 (Spring AiProductAnalysisRequest와 동일)"""
    sessionId: str = Field(..., description="OpenVidu 세션 ID")
    cameraRole: str = Field(..., description="카메라 역할 (KIOSK)")


class DetectedItem(BaseModel):
    """탐지된 상품 정보"""
    barcode: str = Field(..., description="상품 바코드")
    name: str = Field("", description="상품명")
    count: int = Field(1, description="탐지 수량")
    confidence: float = Field(1.0, description="탐지 신뢰도")


class ProductAnalysisResponse(BaseModel):
    """상품 분석 응답 (Spring AiProductAnalysisResponse와 동일)"""
    sessionId: str
    items: List[DetectedItem] = []
    message: str = ""
    capturedAt: str = ""


class VideoRecordRequest(BaseModel):
    """영상 녹화 요청 (Spring AiVideoRecordRequest와 동일)"""
    sessionId: str = Field(..., description="OpenVidu 세션 ID")
    cameraRole: str = Field(..., description="카메라 역할 (MAIN_HALL)")
    action: str = Field(..., description="start 또는 stop")


class VideoRecordResponse(BaseModel):
    """영상 녹화 응답 (Spring AiVideoRecordResponse와 동일)"""
    status: str
    message: str
    sessionId: str
    clipUrl: Optional[str] = None  # 녹화 종료 시 클립 URL


# ============================================================
# 프레임 콜백 (분석 및 녹화용)
# ============================================================

async def analysis_frame_callback(frame, session_id: str, stream_id: str, frame_count: int):
    """
    분석용 프레임 콜백

    수신된 프레임을 저장하고, 녹화 중이면 녹화 버퍼에 추가합니다.
    """
    # 최신 프레임 저장 (상품 분석 캡처용)
    # stream_id에서 camera_role 추출 시도
    camera_role = "UNKNOWN"
    if "kiosk" in stream_id.lower():
        camera_role = "KIOSK"
    elif "main" in stream_id.lower() or "hall" in stream_id.lower():
        camera_role = "MAIN_HALL"
    else:
        # 기본적으로 첫 번째 스트림은 MAIN_HALL로 취급
        camera_role = "MAIN_HALL"

    if session_id not in captured_frames:
        captured_frames[session_id] = {}
    captured_frames[session_id][camera_role] = {
        "frame": frame,
        "stream_id": stream_id,
        "frame_count": frame_count,
        "captured_at": datetime.now()
    }
    # 모든 스트림에 대해서도 저장 (스트림 ID로 접근 가능)
    captured_frames[session_id][stream_id] = {
        "frame": frame,
        "stream_id": stream_id,
        "frame_count": frame_count,
        "captured_at": datetime.now()
    }

    # 녹화 중이면 프레임 버퍼에 추가 (video_router에서 처리)
    try:
        from app.api.video_router import recording_sessions
        if session_id in recording_sessions:
            recording_session = recording_sessions[session_id]
            if recording_session.is_recording:
                # 30프레임마다 1개만 저장 (메모리 절약)
                if frame_count % 30 == 0:
                    try:
                        img = frame.to_ndarray(format="bgr24")
                        recording_session.add_frame(img)
                    except Exception as e:
                        print(f"[Analysis] 녹화 프레임 저장 오류: {e}")
    except ImportError:
        pass

    # 디버그 콜백 호출
    try:
        from app.api.debug_router import debug_frame_callback
        await debug_frame_callback(frame, session_id, stream_id, frame_count)
    except ImportError:
        pass

    # 기존 FrameSampler 콜백도 호출 (AI 탐지용)
    sampler = get_sampler()
    await sampler.process_frame(frame, session_id, stream_id, frame_count)


# ============================================================
# API 엔드포인트
# ============================================================

@router.post("/start", response_model=AnalysisStartResponse)
async def start_analysis(request: AnalysisStartRequest):
    """
    AI 분석 시작

    Spring 백엔드의 AiServerService.startAnalysis()에서 호출합니다.

    1. 세션에 대한 OpenVidu 토큰을 발급받습니다.
    2. OpenVidu WebSocket으로 세션에 연결합니다.
    3. 지정된 카메라들의 스트림을 구독합니다.
    """
    session_id = request.sessionId
    cameras = request.cameras

    print(f"\n{'='*60}")
    print(f"[Analysis API] 분석 시작 요청")
    print(f"  - Session ID: {session_id}")
    print(f"  - Cameras: {cameras}")
    print(f"{'='*60}")

    # 이미 연결된 세션인지 확인
    if session_id in active_clients:
        client = active_clients[session_id]
        if client.connected:
            return AnalysisStartResponse(
                status="already_connected",
                message=f"세션 {session_id}에 이미 연결되어 있습니다",
                sessionId=session_id,
                connectedCameras=cameras
            )
        else:
            await client.disconnect()
            del active_clients[session_id]

    # 1. OpenVidu 토큰 발급
    print("[Analysis API] Step 1: 토큰 발급 중...")
    token = await get_openvidu_token(session_id)

    if not token:
        print("[Analysis API] 토큰 발급 실패")
        raise HTTPException(
            status_code=404,
            detail=f"세션 {session_id}을 찾을 수 없거나 토큰 발급에 실패했습니다"
        )

    print(f"[Analysis API] 토큰 발급 성공: {token[:50]}...")

    # 2. OpenVidu 클라이언트 생성 및 연결
    print("[Analysis API] Step 2: OpenVidu 세션 연결 중...")

    client = OpenViduClient(
        session_id=session_id,
        token=token,
        on_frame_callback=analysis_frame_callback
    )

    success = await client.connect()

    if not success:
        print("[Analysis API] OpenVidu 연결 실패")
        raise HTTPException(
            status_code=500,
            detail="OpenVidu 세션 연결에 실패했습니다"
        )

    # 클라이언트 저장
    active_clients[session_id] = client

    print(f"[Analysis API] 분석 시작 완료: {session_id}")
    print(f"[Analysis API] 활성 스트림: {client.get_active_streams()}")

    return AnalysisStartResponse(
        status="success",
        message=f"세션 {session_id} 분석이 시작되었습니다",
        sessionId=session_id,
        connectedCameras=cameras
    )


@router.post("/stop/{session_id}")
async def stop_analysis(session_id: str):
    """
    AI 분석 종료

    세션 연결을 해제하고 리소스를 정리합니다.
    """
    print(f"[Analysis API] 분석 종료 요청: {session_id}")

    if session_id not in active_clients:
        raise HTTPException(
            status_code=404,
            detail=f"세션 {session_id}을 찾을 수 없습니다"
        )

    client = active_clients[session_id]
    await client.disconnect()
    del active_clients[session_id]

    # 관련 데이터 정리
    captured_frames.pop(session_id, None)
    recording_states.pop(session_id, None)

    return {
        "status": "success",
        "message": f"세션 {session_id} 분석이 종료되었습니다"
    }


@router.get("/status")
async def get_analysis_status():
    """모든 분석 세션 상태 조회"""
    sessions = []

    for session_id, client in active_clients.items():
        sessions.append({
            "sessionId": session_id,
            "connected": client.connected,
            "activeStreams": client.get_active_streams(),
            "participantCount": len(client.participants),
            "isRecording": session_id in recording_states
        })

    return {
        "activeSessions": len(sessions),
        "sessions": sessions
    }
