"""
영상 수신 모니터링 API

FE Publisher에서 송출하는 영상 스트림을 터미널에서 확인합니다.

사용법:
1. FastAPI 서버 실행: python main.py
2. FE에서 http://localhost:3000/dev/publisher 접속
3. 세션 ID 확인/입력 (기본값: store_105)
4. 카메라 시작 → 송출 시작
5. AI 서버에서: POST /analysis/start {"sessionId": "store_105", "cameras": ["KIOSK"]}
6. 터미널에서 영상 정보 확인
"""

import asyncio
import os
from datetime import datetime
from typing import Dict, Optional
from fastapi import APIRouter

router = APIRouter()


# ============================================================
# 프레임 수신 모니터
# ============================================================

class FrameMonitor:
    """프레임 수신 상태 모니터링"""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.total_frames = 0
        self.first_frame_time: Optional[datetime] = None
        self.last_frame_time: Optional[datetime] = None
        self.frame_times: list = []  # FPS 계산용
        self.last_width = 0
        self.last_height = 0
        self.last_format = ""

    def record_frame(self, width: int, height: int, format_str: str = "bgr24"):
        """프레임 수신 기록"""
        now = datetime.now()

        if self.first_frame_time is None:
            self.first_frame_time = now
            self._print_first_frame(width, height, format_str)

        # FPS 계산 (최근 30개 타임스탬프 유지)
        self.frame_times.append(now)
        if len(self.frame_times) > 30:
            self.frame_times.pop(0)

        self.last_frame_time = now
        self.total_frames += 1
        self.last_width = width
        self.last_height = height
        self.last_format = format_str

    def _print_first_frame(self, width: int, height: int, format_str: str):
        """첫 프레임 수신 시 출력"""
        print("\n")
        print("=" * 70)
        print("🎬 첫 프레임 수신!")
        print("=" * 70)
        print(f"  세션 ID    : {self.session_id}")
        print(f"  해상도     : {width} x {height} pixels")
        print(f"  포맷       : {format_str}")
        print(f"  수신 시각  : {datetime.now().strftime('%H:%M:%S.%f')[:-3]}")
        print("=" * 70)
        print("\n프레임 수신 중... (30프레임마다 상태 출력)\n")

    def get_current_fps(self) -> float:
        """현재 FPS 계산"""
        if len(self.frame_times) < 2:
            return 0.0
        time_span = (self.frame_times[-1] - self.frame_times[0]).total_seconds()
        if time_span <= 0:
            return 0.0
        return (len(self.frame_times) - 1) / time_span

    def get_elapsed_seconds(self) -> float:
        """총 수신 시간"""
        if not self.first_frame_time:
            return 0.0
        return (datetime.now() - self.first_frame_time).total_seconds()

    def print_status(self, stream_id: str, frame_count: int):
        """30프레임마다 상태 출력"""
        fps = self.get_current_fps()
        elapsed = self.get_elapsed_seconds()

        print(f"[{datetime.now().strftime('%H:%M:%S')}] "
              f"Frame #{frame_count:5d} | "
              f"FPS: {fps:5.1f} | "
              f"Size: {self.last_width}x{self.last_height} | "
              f"Total: {self.total_frames} | "
              f"Time: {elapsed:.1f}s | "
              f"Stream: {stream_id[:20]}")

    def to_dict(self) -> dict:
        return {
            "sessionId": self.session_id,
            "totalFrames": self.total_frames,
            "currentFps": round(self.get_current_fps(), 2),
            "elapsedSeconds": round(self.get_elapsed_seconds(), 2),
            "resolution": f"{self.last_width}x{self.last_height}",
            "format": self.last_format,
            "isReceiving": self.last_frame_time and (datetime.now() - self.last_frame_time).total_seconds() < 2
        }


# 세션별 모니터 (session_id -> FrameMonitor)
monitors: Dict[str, FrameMonitor] = {}


# ============================================================
# 프레임 콜백 (analysis_router에서 호출됨)
# ============================================================

async def debug_frame_callback(frame, session_id: str, stream_id: str, frame_count: int):
    """
    프레임 수신 시 호출되는 콜백

    터미널에 프레임 정보를 출력합니다.
    """
    # 모니터 생성/가져오기
    if session_id not in monitors:
        monitors[session_id] = FrameMonitor(session_id)

    monitor = monitors[session_id]

    # 프레임을 numpy 배열로 변환하여 정보 추출
    try:
        img = frame.to_ndarray(format="bgr24")
        height, width = img.shape[:2]
        channels = img.shape[2] if len(img.shape) > 2 else 1
        dtype = str(img.dtype)
        format_str = f"bgr24 (numpy: {dtype}, {channels}ch)"
    except Exception as e:
        print(f"[ERROR] 프레임 변환 실패: {e}")
        return

    # 프레임 기록
    monitor.record_frame(width, height, format_str)

    # 30프레임마다 상태 출력
    if frame_count % 30 == 0:
        monitor.print_status(stream_id, frame_count)


# ============================================================
# API 엔드포인트
# ============================================================

@router.get("/status")
async def get_monitor_status():
    """모든 세션의 수신 상태"""
    return {
        "activeSessions": len(monitors),
        "sessions": [m.to_dict() for m in monitors.values()]
    }


@router.get("/status/{session_id}")
async def get_session_status(session_id: str):
    """특정 세션 수신 상태"""
    if session_id not in monitors:
        return {
            "sessionId": session_id,
            "status": "not_found",
            "message": "세션에서 프레임을 수신한 적이 없습니다"
        }
    return monitors[session_id].to_dict()


@router.post("/clear/{session_id}")
async def clear_session_monitor(session_id: str):
    """세션 모니터 초기화"""
    if session_id in monitors:
        del monitors[session_id]
    return {"status": "success", "message": f"세션 {session_id} 모니터 초기화됨"}


@router.get("/help")
async def get_help():
    """사용 방법 안내"""
    return {
        "title": "영상 수신 모니터링",
        "steps": [
            "1. FastAPI 서버 실행: python main.py",
            "2. FE에서 http://localhost:3000/dev/publisher 접속",
            "3. 세션 ID 확인 (기본값: store_105)",
            "4. '카메라 시작' 클릭 → '송출 시작' 클릭",
            "5. AI 서버에 분석 시작 요청:",
            "   curl -X POST http://localhost:8000/analysis/start \\",
            "     -H 'Content-Type: application/json' \\",
            "     -d '{\"sessionId\": \"store_105\", \"cameras\": [\"KIOSK\"]}'",
            "6. 터미널에서 프레임 수신 로그 확인"
        ],
        "frameInfo": {
            "resolution": "640x480 (FE Publisher 설정)",
            "fps": "30fps (FE Publisher 설정)",
            "format": "bgr24 (OpenCV 호환 numpy array)"
        },
        "apiEndpoints": {
            "GET /debug/status": "모든 세션 수신 상태",
            "GET /debug/status/{session_id}": "특정 세션 상태"
        }
    }
