"""
OpenVidu 세션 연결 및 영상 수신 라우터

이 모듈은 OpenVidu 세션에 연결하여 실시간 영상 스트림을 수신하고,
AI 분석 파이프라인에 프레임을 전달합니다.

프레임 처리 흐름:
1. OpenVidu에서 프레임 수신 (30fps)
2. FrameSampler가 N프레임마다 1개 추출 (기본: 1fps)
3. 전처리 (리사이즈, RGB 변환)
4. AI Detector 콜백 호출 (AI 담당자가 구현)
5. 이상 감지 시 Alert Service로 전달
"""

import asyncio
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.openvidu_service import get_openvidu_token
from app.services.openvidu_client import OpenViduClient
from app.services.frame_sampler import get_sampler, FrameSampler, SampledFrame

router = APIRouter()

# 활성 연결 저장 (session_id -> OpenViduClient)
active_clients: dict[str, OpenViduClient] = {}


async def frame_callback(frame, session_id: str, stream_id: str, frame_count: int):
    """
    OpenVidu에서 프레임 수신 시 호출되는 콜백

    이 함수는 모든 프레임에 대해 호출되며, FrameSampler를 통해
    N프레임마다 샘플링하여 AI 파이프라인으로 전달합니다.
    """
    sampler = get_sampler()
    await sampler.process_frame(frame, session_id, stream_id, frame_count)


def register_detector(callback):
    """
    AI 탐지 콜백 등록 (AI 담당자용 인터페이스)

    AI 담당자가 detector.py에서 이 함수를 호출하여
    탐지 로직을 등록합니다.

    Example:
        from app.api.openvidu_router import register_detector

        async def my_detector(sampled_frame: SampledFrame):
            # YOLO 탐지 로직
            results = model(sampled_frame.image)
            if is_abnormal(results):
                await send_alert(...)

        register_detector(my_detector)
    """
    sampler = get_sampler()
    sampler.register_callback(callback)
    print(f"[OpenViduRouter] AI 탐지기 등록됨: {callback.__name__}")


class JoinSessionRequest(BaseModel):
    session_id: str


class JoinSessionResponse(BaseModel):
    status: str
    message: str
    session_id: str
    active_streams: list[str] = []


@router.post("/join-session", response_model=JoinSessionResponse)
async def join_openvidu_session(request: JoinSessionRequest):
    """
    OpenVidu 세션에 연결하여 비디오 스트림을 수신합니다.

    이 엔드포인트는:
    1. 백엔드 API를 통해 OpenVidu 토큰을 발급받습니다.
    2. OpenVidu WebSocket 시그널링으로 세션에 참가합니다.
    3. 세션 내 모든 퍼블리셔의 스트림을 자동으로 구독합니다.
    4. 수신된 프레임은 등록된 콜백으로 전달됩니다.
    """
    session_id = request.session_id

    # 이미 연결된 세션인지 확인
    if session_id in active_clients:
        client = active_clients[session_id]
        if client.connected:
            return JoinSessionResponse(
                status="already_connected",
                message=f"세션 {session_id}에 이미 연결되어 있습니다",
                session_id=session_id,
                active_streams=client.get_active_streams()
            )
        else:
            # 연결이 끊어진 경우 정리
            await client.disconnect()
            del active_clients[session_id]

    print(f"\n{'='*60}")
    print(f"[OpenVidu] 세션 연결 시작: {session_id}")
    print(f"{'='*60}")

    # 1. 토큰 발급
    print("[OpenVidu] Step 1: 토큰 발급 중...")
    token = await get_openvidu_token(session_id)

    if not token:
        print("[OpenVidu] 토큰 발급 실패")
        raise HTTPException(
            status_code=404,
            detail=f"세션 {session_id}을 찾을 수 없거나 토큰 발급에 실패했습니다"
        )

    print(f"[OpenVidu] 토큰 발급 성공: {token[:50]}...")

    # 2. OpenVidu 클라이언트 생성 및 연결
    print("[OpenVidu] Step 2: WebSocket 연결 중...")

    client = OpenViduClient(
        session_id=session_id,
        token=token,
        on_frame_callback=frame_callback
    )

    success = await client.connect()

    if not success:
        print("[OpenVidu] WebSocket 연결 실패")
        raise HTTPException(
            status_code=500,
            detail="OpenVidu 세션 연결에 실패했습니다"
        )

    # 클라이언트 저장
    active_clients[session_id] = client

    print(f"[OpenVidu] 세션 연결 완료: {session_id}")
    print(f"[OpenVidu] 활성 스트림: {client.get_active_streams()}")

    return JoinSessionResponse(
        status="success",
        message=f"세션 {session_id}에 연결되었습니다",
        session_id=session_id,
        active_streams=client.get_active_streams()
    )


@router.post("/leave-session/{session_id}")
async def leave_session(session_id: str):
    """세션 연결을 종료합니다."""
    if session_id not in active_clients:
        raise HTTPException(
            status_code=404,
            detail=f"세션 {session_id}을 찾을 수 없습니다"
        )

    client = active_clients[session_id]
    await client.disconnect()
    del active_clients[session_id]

    print(f"[OpenVidu] 세션 종료: {session_id}")

    return {
        "status": "success",
        "message": f"세션 {session_id} 연결이 종료되었습니다"
    }


@router.get("/active-sessions")
async def get_active_sessions():
    """현재 연결된 세션 목록을 조회합니다."""
    sessions = []

    for session_id, client in active_clients.items():
        sessions.append({
            "session_id": session_id,
            "connected": client.connected,
            "active_streams": client.get_active_streams(),
            "participant_count": len(client.participants)
        })

    return {
        "count": len(sessions),
        "sessions": sessions
    }


@router.get("/session/{session_id}/streams")
async def get_session_streams(session_id: str):
    """특정 세션의 스트림 목록을 조회합니다."""
    if session_id not in active_clients:
        raise HTTPException(
            status_code=404,
            detail=f"세션 {session_id}을 찾을 수 없습니다"
        )

    client = active_clients[session_id]

    return {
        "session_id": session_id,
        "connected": client.connected,
        "streams": client.get_active_streams(),
        "participants": list(client.participants.keys())
    }
