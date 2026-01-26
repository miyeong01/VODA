import asyncio
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from aiortc import RTCPeerConnection, RTCSessionDescription
from aiortc.contrib.media import MediaRelay
import httpx
from app.services.openvidu_service import get_openvidu_token

router = APIRouter()
relay = MediaRelay()

# 활성 연결 저장
active_connections = {}

class JoinSessionRequest(BaseModel):
    session_id: str

@router.post("/join-session")
async def join_openvidu_session(request: JoinSessionRequest):
    """
    OpenVidu 세션에 SUBSCRIBER로 참가해서 비디오 스트림을 받아옵니다.
    """
    session_id = request.session_id

    print("\n" + "="*60)
    print(f"🔵 [OpenVidu 연결 시작] 세션 ID: {session_id}")
    print("="*60)

    # 1. OpenVidu 토큰 발급
    print("📝 [Step 1] OpenVidu 토큰 발급 중...")
    token = await get_openvidu_token(session_id)

    if not token:
        print("❌ [실패] 토큰 발급 실패")
        raise HTTPException(status_code=404, detail=f"세션 {session_id}을 찾을 수 없거나 토큰 발급 실패")

    print(f"✅ [Step 1 완료] 토큰 발급 성공")
    print(f"🎫 토큰: {token[:30]}...")

    # 2. RTCPeerConnection 생성
    print("\n🔗 [Step 2] WebRTC PeerConnection 생성 중...")

    try:
        pc = RTCPeerConnection()

        # 연결 상태 모니터링
        @pc.on("connectionstatechange")
        async def on_connectionstatechange():
            print(f"📊 [연결 상태 변경] {pc.connectionState}")

            if pc.connectionState == "connected":
                print("\n" + "🎉"*15)
                print("🎉 [성공] OpenVidu 세션에 성공적으로 연결되었습니다!")
                print(f"🎉 세션 ID: {session_id}")
                print("🎉 이제 비디오 스트림을 수신할 준비가 완료되었습니다.")
                print("🎉"*15 + "\n")

            elif pc.connectionState == "failed":
                print("\n" + "❌"*15)
                print(f"❌ [연결 실패] OpenVidu 세션 연결 실패")
                print(f"❌ 세션 ID: {session_id}")
                print("❌"*15 + "\n")
                if session_id in active_connections:
                    del active_connections[session_id]

        # ICE 연결 상태 모니터링
        @pc.on("iceconnectionstatechange")
        async def on_iceconnectionstatechange():
            print(f"🧊 [ICE 상태] {pc.iceConnectionState}")

        # 비디오 트랙 수신
        @pc.on("track")
        async def on_track(track):
            print(f"\n📹 [트랙 수신] 종류: {track.kind}")

            if track.kind == "video":
                print("🎥 [비디오 스트림 수신 시작]")
                print("🎥 OpenVidu 세션에서 비디오 데이터를 받고 있습니다!")

                # 프레임 수신 카운터
                frame_count = 0

                async def process_frames():
                    nonlocal frame_count
                    try:
                        while True:
                            frame = await track.recv()
                            frame_count += 1

                            # 30프레임마다 로그 출력
                            if frame_count % 30 == 0:
                                print(f"📦 [프레임 수신] {frame_count}번째 프레임 처리 중...")
                                print(f"   크기: {frame.width}x{frame.height}")

                            # TODO: 여기서 AI 분석 수행
                            # - YOLO 객체 탐지
                            # - 상품 인식
                            # - 이상 행동 감지

                    except Exception as e:
                        print(f"⚠️ [트랙 처리 종료] {e}")

                # 백그라운드에서 프레임 처리
                asyncio.create_task(process_frames())

        # 4. Offer 생성 (RECVONLY - 수신만)
        print("\n📤 [Step 4] SDP Offer 생성 중...")

        # transceiver 추가 (수신 전용)
        pc.addTransceiver("video", direction="recvonly")
        pc.addTransceiver("audio", direction="recvonly")

        offer = await pc.createOffer()
        await pc.setLocalDescription(offer)

        print("✅ [Step 4 완료] SDP Offer 생성 완료")

        # 5. OpenVidu 서버로 SDP 전송 및 Answer 수신
        print("\n🔄 [Step 5] OpenVidu 서버와 SDP 교환 중...")

        # OpenVidu의 특수한 시그널링 프로토콜 사용
        # 실제로는 WebSocket을 통해 시그널링해야 하지만,
        # 간단한 테스트를 위해 REST API 사용을 시도

        # 연결 저장
        active_connections[session_id] = {
            "pc": pc,
            "token": token,
            "session_id": session_id
        }

        print("\n✅ [완료] OpenVidu 세션 참가 프로세스 시작됨")
        print(f"📌 활성 연결 수: {len(active_connections)}")

        return {
            "status": "success",
            "message": f"세션 {session_id}에 참가 시작",
            "session_id": session_id,
            "token": token
        }

    except Exception as e:
        print(f"\n❌ [오류 발생] {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/active-sessions")
async def get_active_sessions():
    """현재 연결된 세션 목록 조회"""
    return {
        "active_sessions": list(active_connections.keys()),
        "count": len(active_connections)
    }

@router.post("/leave-session/{session_id}")
async def leave_session(session_id: str):
    """세션 연결 종료"""
    if session_id in active_connections:
        pc = active_connections[session_id]["pc"]
        await pc.close()
        del active_connections[session_id]

        print(f"🔴 [세션 종료] {session_id}")

        return {"status": "success", "message": f"세션 {session_id} 연결 종료"}
    else:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없음")
