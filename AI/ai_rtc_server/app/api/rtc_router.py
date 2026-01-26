import time
from fastapi import APIRouter
from aiortc import RTCPeerConnection, RTCSessionDescription, VideoStreamTrack
from aiortc.contrib.media import MediaRelay
from pydantic import BaseModel

router = APIRouter()
relay = MediaRelay()

# 1. 영상 수신 확인용 클래스
class VideoTransformTrack(VideoStreamTrack):
    def __init__(self, track):
        super().__init__()
        self.track = track
        self.counter = 0

    async def recv(self):
        frame = await self.track.recv()
        self.counter += 1

        # 실제 데이터(프레임)가 넘어오고 있는지 30프레임마다 출력
        if self.counter % 30 == 0:
            print(f"📦 [데이터 수신] {self.counter}번째 프레임 통과 중... (정상 작동 중)")
            
        return frame

# 2. 시그널링 데이터 모델
class SignalingData(BaseModel):
    sdp: str
    type: str

@router.post("/offer")
async def offer(params: SignalingData):
    print("\n" + "="*50)
    print("🔔 [STEP 1] 클라이언트로부터 WebRTC Offer 수신!")
    print("="*50)
    
    offer = RTCSessionDescription(sdp=params.sdp, type=params.type)
    pc = RTCPeerConnection()

    # --- 연결 상태 실시간 모니터링 ---
    @pc.on("connectionstatechange")
    async def on_connectionstatechange():
        print(f"📡 [현재 연결 상태]: {pc.connectionState}")
        
        if pc.connectionState == "connected":
            print("\n" + "🚀"*10)
            print("🚀 [최종 성공] WebRTC 연결이 완료되었습니다!")
            print("🚀 이제 실시간 영상 데이터가 들어오기 시작합니다.")
            print("🚀" * 10 + "\n")
            
        elif pc.connectionState in ["failed", "closed"]:
            print("\n" + "❌"*10)
            print(f"❌ [연결 실패/종료] 상태: {pc.connectionState}")
            print("❌ 네트워크 환경이나 SDP 설정을 확인하세요.")
            print("❌" * 10 + "\n")

    # --- 미디어 트랙 감지 ---
    @pc.on("track")
    def on_track(track):
        if track.kind == "video":
            print("🎥 [트랙 감지] 비디오 스트림이 성공적으로 서버에 도착했습니다.")
            # 전처리 및 분석용 트랙 연결
            pc.addTrack(VideoTransformTrack(relay.subscribe(track)))

    # SDP 교환 설정
    try:
        await pc.setRemoteDescription(offer)
        print("✅ [STEP 2] Remote Description 설정 완료")
        
        answer = await pc.createAnswer()
        await pc.setLocalDescription(answer)
        print("✅ [STEP 3] Answer 생성 및 Local Description 설정 완료")
        print("📡 클라이언트에 Answer를 보냅니다. 연결을 대기합니다...\n")

        return {
            "sdp": pc.localDescription.sdp, 
            "type": pc.localDescription.type
        }
    except Exception as e:
        print(f"❗ [오류 발생] SDP 교환 중 에러: {e}")
        return {"error": str(e)}