"""
OpenVidu 2.x WebSocket 시그널링 클라이언트

OpenVidu Browser JS 라이브러리가 사용하는 JSON-RPC 2.0 기반 시그널링 프로토콜을
Python으로 구현합니다.

시그널링 흐름:
1. WebSocket 연결 (wss://openvidu-server/openvidu)
2. joinRoom 메시지 전송 (토큰 포함)
3. participantJoined/participantPublished 이벤트 수신
4. receiveVideoFrom 요청 → SDP Offer 수신
5. SDP Answer 생성 및 전송
6. ICE Candidate 교환
7. 영상 프레임 수신 시작
"""

import asyncio
import json
import ssl
from typing import Callable, Optional, Any
from urllib.parse import urlparse
import websockets
from aiortc import RTCPeerConnection, RTCSessionDescription
from aiortc.sdp import candidate_from_sdp
from aiortc.contrib.media import MediaRelay

from app.core.config import settings


class OpenViduClient:
    """OpenVidu 세션에 연결하여 영상 스트림을 수신하는 클라이언트"""

    def __init__(
        self,
        session_id: str,
        token: str,
        on_frame_callback: Optional[Callable] = None
    ):
        self.session_id = session_id
        self.token = token
        self.on_frame_callback = on_frame_callback

        # WebSocket 연결
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self.ws_url = self._build_ws_url()

        # JSON-RPC 메시지 ID
        self.rpc_id = 0

        # RTCPeerConnection 관리 (stream_id -> pc)
        self.peer_connections: dict[str, RTCPeerConnection] = {}
        self.media_relay = MediaRelay()

        # 참가자 정보 (connection_id -> participant_info)
        self.participants: dict[str, dict] = {}

        # 스트림 정보 (stream_id -> stream_info)
        self.streams: dict[str, dict] = {}

        # 연결 상태
        self.connected = False
        self.connection_id: Optional[str] = None

        # 응답 대기용 Future (rpc_id -> Future)
        self._pending_requests: dict[int, asyncio.Future] = {}

    def _build_ws_url(self) -> str:
        """OpenVidu WebSocket URL 생성"""
        parsed = urlparse(settings.openvidu_url)
        ws_scheme = "wss" if parsed.scheme == "https" else "ws"
        return f"{ws_scheme}://{parsed.netloc}/openvidu"

    def _next_rpc_id(self) -> int:
        """다음 JSON-RPC 메시지 ID 반환"""
        self.rpc_id += 1
        return self.rpc_id

    async def connect(self) -> bool:
        """OpenVidu 세션에 연결"""
        print(f"\n{'='*60}")
        print(f"[OpenViduClient] 세션 연결 시작: {self.session_id}")
        print(f"{'='*60}")

        try:
            # SSL 컨텍스트 (자체 서명 인증서 허용)
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE

            # WebSocket 연결
            print(f"[OpenViduClient] WebSocket 연결 중: {self.ws_url}")
            self.ws = await websockets.connect(
                self.ws_url,
                ssl=ssl_context,
                ping_interval=25,
                ping_timeout=120,
                close_timeout=10
            )
            print("[OpenViduClient] WebSocket 연결 성공")

            # 메시지 수신 태스크 시작
            asyncio.create_task(self._receive_messages())

            # joinRoom 요청
            success = await self._join_room()
            if success:
                self.connected = True
                print(f"[OpenViduClient] 세션 참가 성공: {self.session_id}")
                return True
            else:
                print("[OpenViduClient] 세션 참가 실패")
                return False

        except Exception as e:
            print(f"[OpenViduClient] 연결 오류: {e}")
            import traceback
            traceback.print_exc()
            return False

    async def _join_room(self) -> bool:
        """joinRoom RPC 요청"""
        print("[OpenViduClient] joinRoom 요청 중...")

        # 토큰에서 세션 정보 추출
        # OpenVidu 토큰 형식: wss://server/openvidu?sessionId=xxx&token=yyy
        # 또는 단순 토큰 문자열

        request = {
            "jsonrpc": "2.0",
            "method": "joinRoom",
            "params": {
                "token": self.token,
                "session": self.session_id,
                "platform": "Python AI Server",
                "metadata": json.dumps({"clientData": "AI-Analyzer"}),
                "secret": "",
                "recorder": False
            },
            "id": self._next_rpc_id()
        }

        response = await self._send_request(request)

        if response and "result" in response:
            result = response["result"]
            self.connection_id = result.get("id")
            print(f"[OpenViduClient] 연결 ID: {self.connection_id}")

            # 디버그: 전체 응답 구조 출력
            print(f"[OpenViduClient] joinRoom 응답 키: {result.keys()}")

            # 기존 참가자 및 스트림 정보 처리
            participants = result.get("value", [])
            print(f"[OpenViduClient] 참가자 수: {len(participants)}")

            for participant in participants:
                # 디버그: 참가자 정보 출력
                print(f"[OpenViduClient] 참가자 정보: {participant}")
                await self._handle_participant(participant)

            return True

        return False

    async def _send_request(self, request: dict, timeout: float = 30.0) -> Optional[dict]:
        """JSON-RPC 요청 전송 및 응답 대기"""
        if not self.ws:
            return None

        rpc_id = request["id"]
        future = asyncio.get_event_loop().create_future()
        self._pending_requests[rpc_id] = future

        try:
            await self.ws.send(json.dumps(request))
            response = await asyncio.wait_for(future, timeout=timeout)
            return response
        except asyncio.TimeoutError:
            print(f"[OpenViduClient] 요청 타임아웃 (id={rpc_id})")
            return None
        finally:
            self._pending_requests.pop(rpc_id, None)

    async def _send_notification(self, method: str, params: dict):
        """JSON-RPC 알림 전송 (응답 대기 없음)"""
        if not self.ws:
            return

        notification = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params,
            "id": self._next_rpc_id()
        }
        await self.ws.send(json.dumps(notification))

    async def _receive_messages(self):
        """WebSocket 메시지 수신 루프"""
        if not self.ws:
            return

        try:
            async for message in self.ws:
                await self._handle_message(json.loads(message))
        except websockets.exceptions.ConnectionClosed as e:
            print(f"[OpenViduClient] WebSocket 연결 종료: {e}")
            self.connected = False
        except Exception as e:
            print(f"[OpenViduClient] 메시지 수신 오류: {e}")
            import traceback
            traceback.print_exc()

    async def _handle_message(self, message: dict):
        """수신된 메시지 처리"""
        # 응답 메시지 (id가 있는 경우)
        if "id" in message and message["id"] in self._pending_requests:
            future = self._pending_requests[message["id"]]
            if not future.done():
                future.set_result(message)
            return

        # 이벤트 메시지
        method = message.get("method")

        if method == "participantJoined":
            await self._on_participant_joined(message.get("params", {}))
        elif method == "participantLeft":
            await self._on_participant_left(message.get("params", {}))
        elif method == "participantPublished":
            await self._on_participant_published(message.get("params", {}))
        elif method == "participantUnpublished":
            await self._on_participant_unpublished(message.get("params", {}))
        elif method == "iceCandidate":
            await self._on_ice_candidate(message.get("params", {}))
        elif method == "sendMessage":
            pass  # 채팅 메시지 무시
        else:
            print(f"[OpenViduClient] 알 수 없는 메시지: {method}")

    async def _handle_participant(self, participant: dict):
        """참가자 정보 처리"""
        connection_id = participant.get("id")
        if not connection_id:
            return

        self.participants[connection_id] = participant
        print(f"[OpenViduClient] 참가자 발견: {connection_id}")

        # 퍼블리셔의 스트림 구독
        streams = participant.get("streams", [])
        for stream in streams:
            await self._subscribe_to_stream(connection_id, stream)

    async def _on_participant_joined(self, params: dict):
        """새 참가자 입장"""
        connection_id = params.get("id")
        print(f"[OpenViduClient] 참가자 입장: {connection_id}")
        self.participants[connection_id] = params

    async def _on_participant_left(self, params: dict):
        """참가자 퇴장"""
        connection_id = params.get("connectionId") or params.get("id")
        print(f"[OpenViduClient] 참가자 퇴장: {connection_id}")
        self.participants.pop(connection_id, None)

    async def _on_participant_published(self, params: dict):
        """참가자가 스트림 퍼블리시"""
        connection_id = params.get("id")
        streams = params.get("streams", [])

        print(f"[OpenViduClient] 스트림 퍼블리시: {connection_id}, 스트림 수: {len(streams)}")

        for stream in streams:
            await self._subscribe_to_stream(connection_id, stream)

    async def _on_participant_unpublished(self, params: dict):
        """참가자가 스트림 언퍼블리시"""
        connection_id = params.get("id")
        print(f"[OpenViduClient] 스트림 언퍼블리시: {connection_id}")

        # 해당 연결의 PeerConnection 정리
        for stream_id, pc in list(self.peer_connections.items()):
            if stream_id.startswith(connection_id):
                await pc.close()
                del self.peer_connections[stream_id]

    async def _subscribe_to_stream(self, connection_id: str, stream: dict):
        """스트림 구독"""
        stream_id = stream.get("id")
        if not stream_id:
            return

        print(f"\n[OpenViduClient] 스트림 구독 시작: {stream_id}")

        # RTCPeerConnection 생성
        pc = RTCPeerConnection()
        self.peer_connections[stream_id] = pc

        # ICE 연결 상태 모니터링
        @pc.on("iceconnectionstatechange")
        async def on_ice_state():
            print(f"[OpenViduClient] ICE 상태 ({stream_id}): {pc.iceConnectionState}")

        # ICE Candidate 전송
        @pc.on("icecandidate")
        async def on_ice_candidate(candidate):
            if candidate:
                await self._send_ice_candidate(stream_id, candidate)

        # 트랙 수신
        @pc.on("track")
        def on_track(track):
            print(f"[OpenViduClient] 트랙 수신: {track.kind} ({stream_id})")
            if track.kind == "video":
                asyncio.create_task(
                    self._process_video_track(track, stream_id)
                )

        # receiveVideoFrom 요청으로 SDP Offer 받기
        await self._receive_video_from(stream_id, connection_id)

    async def _receive_video_from(self, stream_id: str, sender_connection_id: str):
        """receiveVideoFrom RPC 요청"""
        pc = self.peer_connections.get(stream_id)
        if not pc:
            return

        # 수신 전용 트랜시버 추가
        pc.addTransceiver("video", direction="recvonly")
        pc.addTransceiver("audio", direction="recvonly")

        request = {
            "jsonrpc": "2.0",
            "method": "receiveVideoFrom",
            "params": {
                "sender": f"{sender_connection_id}_{stream_id}",
                "sdpOffer": ""  # 빈 offer로 요청하면 서버가 offer를 생성
            },
            "id": self._next_rpc_id()
        }

        # 먼저 로컬 offer 생성
        offer = await pc.createOffer()
        await pc.setLocalDescription(offer)
        request["params"]["sdpOffer"] = pc.localDescription.sdp

        print(f"[OpenViduClient] receiveVideoFrom 요청: {stream_id}")
        response = await self._send_request(request)

        if response and "result" in response:
            sdp_answer = response["result"].get("sdpAnswer")
            if sdp_answer:
                answer = RTCSessionDescription(sdp=sdp_answer, type="answer")
                await pc.setRemoteDescription(answer)
                print(f"[OpenViduClient] SDP Answer 설정 완료: {stream_id}")
        elif response and "error" in response:
            print(f"[OpenViduClient] receiveVideoFrom 오류: {response['error']}")

    async def _send_ice_candidate(self, stream_id: str, candidate):
        """ICE Candidate 전송"""
        await self._send_notification("onIceCandidate", {
            "endpointName": stream_id,
            "candidate": candidate.candidate,
            "sdpMid": candidate.sdpMid,
            "sdpMLineIndex": candidate.sdpMLineIndex
        })

    async def _on_ice_candidate(self, params: dict):
        """원격 ICE Candidate 수신"""
        endpoint = params.get("endpointName") or params.get("senderConnectionId")
        candidate_str = params.get("candidate")
        sdp_mid = params.get("sdpMid")
        sdp_mline_index = params.get("sdpMLineIndex")

        if not candidate_str:
            return

        # 해당 endpoint의 PeerConnection 찾기
        pc = None
        matched_stream = None
        for stream_id, peer_conn in self.peer_connections.items():
            if endpoint and (endpoint in stream_id or stream_id in endpoint):
                pc = peer_conn
                matched_stream = stream_id
                break

        if not pc:
            # endpoint가 없으면 첫 번째 PeerConnection 사용
            if self.peer_connections:
                matched_stream, pc = next(iter(self.peer_connections.items()))

        if pc:
            try:
                # aiortc 방식: SDP 문자열에서 candidate 파싱
                sdp_line = candidate_str
                if not sdp_line.startswith("candidate:"):
                    if "candidate:" in sdp_line:
                        sdp_line = "candidate:" + sdp_line.split("candidate:", 1)[1]

                candidate = candidate_from_sdp(sdp_line)
                candidate.sdpMid = sdp_mid
                candidate.sdpMLineIndex = sdp_mline_index

                await pc.addIceCandidate(candidate)
                print(f"[ICE] Candidate 추가 성공: {sdp_line[:50]}...")
            except Exception as e:
                print(f"[ICE] Candidate 파싱 실패: {e}, 원본: {candidate_str[:50]}...")

    async def _process_video_track(self, track, stream_id: str):
        """비디오 트랙에서 프레임 처리"""
        print()
        print("=" * 70)
        print(f"🎥 비디오 트랙 연결됨!")
        print("=" * 70)
        print(f"  세션 ID   : {self.session_id}")
        print(f"  스트림 ID : {stream_id}")
        print("=" * 70)
        print()

        frame_count = 0
        first_frame_logged = False

        try:
            while True:
                frame = await track.recv()
                frame_count += 1

                # 첫 프레임 상세 정보
                if not first_frame_logged:
                    print()
                    print("-" * 70)
                    print("📊 프레임 상세 정보 (첫 프레임 기준)")
                    print("-" * 70)
                    print(f"  해상도       : {frame.width} x {frame.height} pixels")
                    print(f"  픽셀 포맷    : {frame.format.name if hasattr(frame.format, 'name') else frame.format}")
                    print(f"  타임베이스   : {frame.time_base if hasattr(frame, 'time_base') else 'N/A'}")
                    print(f"  PTS          : {frame.pts if hasattr(frame, 'pts') else 'N/A'}")
                    print("-" * 70)
                    print()
                    first_frame_logged = True

                # 콜백 호출
                if self.on_frame_callback:
                    await self.on_frame_callback(
                        frame=frame,
                        session_id=self.session_id,
                        stream_id=stream_id,
                        frame_count=frame_count
                    )

        except Exception as e:
            print()
            print(f"[OpenViduClient] 프레임 처리 종료 ({stream_id}): {e}")
            print(f"  총 수신 프레임: {frame_count}")

    async def disconnect(self):
        """세션 연결 종료"""
        print(f"[OpenViduClient] 세션 연결 종료: {self.session_id}")

        # PeerConnection 정리
        for stream_id, pc in self.peer_connections.items():
            await pc.close()
        self.peer_connections.clear()

        # WebSocket 종료
        if self.ws:
            await self.ws.close()
            self.ws = None

        self.connected = False

    def get_active_streams(self) -> list[str]:
        """현재 활성 스트림 목록 반환"""
        return list(self.peer_connections.keys())
