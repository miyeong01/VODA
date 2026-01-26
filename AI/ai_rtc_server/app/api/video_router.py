"""
영상 녹화 API 라우터

Spring 백엔드의 AiServerService.startVideoRecording()/stopVideoRecording()에서 호출하는 API입니다.
MAIN_HALL 카메라의 영상을 녹화하고 클립 URL을 반환합니다.
"""

import asyncio
import os
import uuid
from datetime import datetime
from typing import Optional, Dict, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import cv2
import numpy as np

from app.core.config import settings

router = APIRouter()


# ============================================================
# 녹화 상태 관리
# ============================================================

class RecordingSession:
    """녹화 세션 정보"""
    def __init__(self, session_id: str, camera_role: str):
        self.session_id = session_id
        self.camera_role = camera_role
        self.recording_id = str(uuid.uuid4())[:8]
        self.started_at = datetime.now()
        self.frames: List[dict] = []  # {"frame": ndarray, "timestamp": datetime}
        self.is_recording = True
        self.video_writer = None
        self.output_path: Optional[str] = None

    def add_frame(self, frame, timestamp: datetime = None):
        """프레임 추가"""
        if self.is_recording:
            self.frames.append({
                "frame": frame,
                "timestamp": timestamp or datetime.now()
            })

    def get_duration_seconds(self) -> float:
        """녹화 시간 (초)"""
        return (datetime.now() - self.started_at).total_seconds()


# 활성 녹화 세션 (session_id -> RecordingSession)
recording_sessions: Dict[str, RecordingSession] = {}


# ============================================================
# Request/Response 모델
# ============================================================

class VideoRecordRequest(BaseModel):
    """영상 녹화 요청"""
    sessionId: str = Field(..., description="OpenVidu 세션 ID")
    cameraRole: str = Field(default="MAIN_HALL", description="카메라 역할")
    action: str = Field(..., description="start 또는 stop")


class VideoRecordResponse(BaseModel):
    """영상 녹화 응답"""
    status: str
    message: str
    sessionId: str
    clipUrl: Optional[str] = None
    duration: Optional[float] = None


# ============================================================
# 녹화 프레임 콜백
# ============================================================

async def recording_frame_callback(frame, session_id: str, stream_id: str, frame_count: int):
    """
    녹화용 프레임 콜백

    analysis_router에서 호출됩니다.
    녹화 중인 세션에 프레임을 저장합니다.
    """
    if session_id not in recording_sessions:
        return

    session = recording_sessions[session_id]
    if not session.is_recording:
        return

    # 모든 프레임을 저장하면 메모리 부족
    # 30fps 기준으로 1fps만 저장 (메모리 절약)
    if frame_count % 30 == 0:
        try:
            # VideoFrame을 numpy 배열로 변환
            img = frame.to_ndarray(format="bgr24")
            session.add_frame(img)

            if len(session.frames) % 10 == 0:
                print(f"[VideoRouter] 녹화 중: {session_id}, "
                      f"프레임 수: {len(session.frames)}, "
                      f"시간: {session.get_duration_seconds():.1f}초")
        except Exception as e:
            print(f"[VideoRouter] 프레임 저장 오류: {e}")


def register_recording_callback():
    """녹화 콜백을 analysis_router에 등록"""
    try:
        from app.api.analysis_router import analysis_frame_callback
        # analysis_router의 콜백이 recording_frame_callback을 호출하도록
        # 이미 analysis_router에서 처리됨
        print("[VideoRouter] 녹화 콜백 등록 완료")
    except ImportError:
        print("[VideoRouter] analysis_router를 찾을 수 없음")


# ============================================================
# 영상 저장 함수
# ============================================================

def save_video(session: RecordingSession, output_dir: str = "recordings") -> Optional[str]:
    """
    녹화된 프레임을 비디오 파일로 저장

    Args:
        session: 녹화 세션
        output_dir: 출력 디렉토리

    Returns:
        저장된 파일 경로 또는 None
    """
    if not session.frames:
        print(f"[VideoRouter] 저장할 프레임 없음: {session.session_id}")
        return None

    # 출력 디렉토리 생성
    os.makedirs(output_dir, exist_ok=True)

    # 파일명 생성
    timestamp = session.started_at.strftime("%Y%m%d_%H%M%S")
    filename = f"{session.session_id}_{timestamp}_{session.recording_id}.mp4"
    output_path = os.path.join(output_dir, filename)

    try:
        # 첫 프레임에서 크기 추출
        first_frame = session.frames[0]["frame"]
        height, width = first_frame.shape[:2]

        # VideoWriter 생성 (H.264 코덱)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        fps = 1.0  # 1fps로 저장 (30프레임마다 1개 저장했으므로)

        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        # 프레임 쓰기
        for frame_data in session.frames:
            writer.write(frame_data["frame"])

        writer.release()

        print(f"[VideoRouter] 비디오 저장 완료: {output_path}")
        print(f"  - 프레임 수: {len(session.frames)}")
        print(f"  - 해상도: {width}x{height}")
        print(f"  - 길이: {len(session.frames)}초")

        return output_path

    except Exception as e:
        print(f"[VideoRouter] 비디오 저장 오류: {e}")
        import traceback
        traceback.print_exc()
        return None


# ============================================================
# API 엔드포인트
# ============================================================

@router.post("/record", response_model=VideoRecordResponse)
async def handle_video_record(request: VideoRecordRequest):
    """
    영상 녹화 시작/종료 API

    Spring 백엔드의 AiServerService에서 호출합니다.

    action="start": 녹화 시작
    action="stop": 녹화 종료 및 클립 URL 반환
    """
    session_id = request.sessionId
    camera_role = request.cameraRole
    action = request.action.lower()

    print(f"\n{'='*60}")
    print(f"[Video API] 녹화 {action} 요청")
    print(f"  - Session ID: {session_id}")
    print(f"  - Camera Role: {camera_role}")
    print(f"{'='*60}")

    if action == "start":
        return await start_recording(session_id, camera_role)
    elif action == "stop":
        return await stop_recording(session_id)
    else:
        raise HTTPException(
            status_code=400,
            detail=f"알 수 없는 action: {action}. 'start' 또는 'stop'을 사용하세요."
        )


async def start_recording(session_id: str, camera_role: str) -> VideoRecordResponse:
    """녹화 시작"""
    # 이미 녹화 중인지 확인
    if session_id in recording_sessions:
        existing = recording_sessions[session_id]
        if existing.is_recording:
            return VideoRecordResponse(
                status="already_recording",
                message=f"세션 {session_id}는 이미 녹화 중입니다",
                sessionId=session_id,
                duration=existing.get_duration_seconds()
            )

    # 세션 연결 확인
    try:
        from app.api.analysis_router import active_clients
        client = active_clients.get(session_id)
        if not client or not client.connected:
            raise HTTPException(
                status_code=404,
                detail=f"세션 {session_id}이 연결되어 있지 않습니다. 먼저 /analysis/start를 호출하세요."
            )
    except ImportError:
        print("[VideoRouter] analysis_router를 찾을 수 없음 - 연결 확인 스킵")

    # 녹화 세션 생성
    session = RecordingSession(session_id, camera_role)
    recording_sessions[session_id] = session

    print(f"[Video API] 녹화 시작: {session_id}, recording_id={session.recording_id}")

    return VideoRecordResponse(
        status="success",
        message=f"세션 {session_id} 녹화가 시작되었습니다",
        sessionId=session_id
    )


async def stop_recording(session_id: str) -> VideoRecordResponse:
    """녹화 종료"""
    if session_id not in recording_sessions:
        raise HTTPException(
            status_code=404,
            detail=f"세션 {session_id}의 녹화를 찾을 수 없습니다"
        )

    session = recording_sessions[session_id]
    session.is_recording = False
    duration = session.get_duration_seconds()

    print(f"[Video API] 녹화 종료: {session_id}")
    print(f"  - 녹화 시간: {duration:.1f}초")
    print(f"  - 프레임 수: {len(session.frames)}")

    # 비디오 파일 저장
    clip_url = None
    if session.frames:
        output_path = save_video(session)
        if output_path:
            # 로컬 파일 경로를 URL로 변환
            # 실제 환경에서는 S3 업로드 등을 수행
            clip_url = f"/recordings/{os.path.basename(output_path)}"

    # 세션 정리
    del recording_sessions[session_id]

    return VideoRecordResponse(
        status="success",
        message=f"세션 {session_id} 녹화가 종료되었습니다",
        sessionId=session_id,
        clipUrl=clip_url,
        duration=duration
    )


@router.get("/status/{session_id}")
async def get_recording_status(session_id: str):
    """녹화 상태 조회"""
    if session_id not in recording_sessions:
        return {
            "sessionId": session_id,
            "isRecording": False,
            "message": "녹화 세션을 찾을 수 없습니다"
        }

    session = recording_sessions[session_id]

    return {
        "sessionId": session_id,
        "isRecording": session.is_recording,
        "recordingId": session.recording_id,
        "cameraRole": session.camera_role,
        "startedAt": session.started_at.isoformat(),
        "duration": session.get_duration_seconds(),
        "frameCount": len(session.frames)
    }


@router.get("/list")
async def list_recordings():
    """모든 녹화 세션 조회"""
    sessions = []

    for session_id, session in recording_sessions.items():
        sessions.append({
            "sessionId": session_id,
            "recordingId": session.recording_id,
            "cameraRole": session.camera_role,
            "isRecording": session.is_recording,
            "duration": session.get_duration_seconds(),
            "frameCount": len(session.frames)
        })

    return {
        "count": len(sessions),
        "sessions": sessions
    }
