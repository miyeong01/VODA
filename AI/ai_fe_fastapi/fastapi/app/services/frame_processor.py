"""
프레임 처리 및 버퍼링 서비스

이 모듈은 WebSocket으로 수신한 프레임을 처리하고
카메라별로 버퍼링합니다.
"""
import base64
import logging
import numpy as np
import cv2
from datetime import datetime
from collections import deque
from typing import Dict, Optional, Callable, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class FrameData:
    """프레임 데이터 구조체"""
    session_id: str
    camera_role: str  # 'KIOSK' or 'MAIN_HALL'
    timestamp: int
    image: np.ndarray  # OpenCV 이미지 (BGR)
    received_at: datetime = field(default_factory=datetime.now)


class FrameBuffer:
    """
    카메라별 프레임 버퍼

    최근 N개의 프레임을 순환 버퍼로 유지합니다.
    약 10fps로 30초 = 300프레임
    """

    def __init__(self, maxlen: int = 300):
        self.buffer: deque = deque(maxlen=maxlen)
        self.frame_count: int = 0
        self.last_frame_time: Optional[datetime] = None

    def add_frame(self, frame: FrameData):
        """프레임 추가"""
        self.buffer.append(frame)
        self.frame_count += 1
        self.last_frame_time = datetime.now()

    def get_recent_frames(self, count: int = 30) -> list:
        """최근 N개 프레임 조회"""
        return list(self.buffer)[-count:]

    def get_all_frames(self) -> list:
        """모든 버퍼 프레임 조회"""
        return list(self.buffer)

    def clear(self):
        """버퍼 초기화"""
        self.buffer.clear()
        self.frame_count = 0


# 세션별, 카메라별 프레임 버퍼 저장소
# 구조: { session_id: { camera_role: FrameBuffer } }
_frame_buffers: Dict[str, Dict[str, FrameBuffer]] = {}

# 프레임 처리 콜백 함수
_kiosk_callback: Optional[Callable[[FrameData], Any]] = None
_hall_callback: Optional[Callable[[FrameData], Any]] = None


def get_or_create_buffer(session_id: str, camera_role: str) -> FrameBuffer:
    """세션/카메라별 버퍼 조회 또는 생성"""
    if session_id not in _frame_buffers:
        _frame_buffers[session_id] = {}

    if camera_role not in _frame_buffers[session_id]:
        _frame_buffers[session_id][camera_role] = FrameBuffer(maxlen=300)
        logger.info(f"[Buffer] 새 버퍼 생성: {session_id}/{camera_role}")

    return _frame_buffers[session_id][camera_role]


def decode_base64_image(base64_string: str) -> Optional[np.ndarray]:
    """
    Step 3: Base64 문자열을 OpenCV 이미지로 변환

    Base64 인코딩된 이미지를 numpy array (OpenCV 포맷)로 디코딩합니다.

    Args:
        base64_string: Base64 인코딩된 이미지 문자열

    Returns:
        numpy array (BGR 포맷) 또는 None
    """
    try:
        # Base64 prefix 제거 (data:image/png;base64, 형태 처리)
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]

        # Base64 디코딩 -> 바이트 배열
        image_bytes = base64.b64decode(base64_string)

        # 바이트 배열 -> numpy 배열
        nparr = np.frombuffer(image_bytes, np.uint8)

        # numpy 배열 -> OpenCV 이미지 (BGR)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            logger.warning("[Decode] 이미지 디코딩 실패: 유효하지 않은 이미지 데이터")
            return None

        return image

    except Exception as e:
        logger.error(f"[Decode] Base64 디코딩 오류: {e}")
        return None


def process_frame(data: dict) -> Optional[FrameData]:
    """
    Step 4: 수신된 프레임 처리 및 라우팅

    WebSocket으로 수신한 JSON 데이터를 파싱하고
    카메라 역할에 따라 적절한 처리 함수로 라우팅합니다.

    Args:
        data: {
            "sessionId": "...",
            "cameraRole": "KIOSK" | "MAIN_HALL",
            "timestamp": 123456789,
            "image": "base64String..."
        }

    Returns:
        FrameData 객체 또는 None
    """
    try:
        # JSON 데이터 파싱
        session_id = data.get("sessionId", "unknown")
        camera_role = data.get("cameraRole", "UNKNOWN")
        timestamp = data.get("timestamp", 0)
        base64_image = data.get("image", "")

        if not base64_image:
            logger.warning("[Process] 이미지 데이터 없음")
            return None

        # Base64 -> OpenCV 이미지 변환
        image = decode_base64_image(base64_image)
        if image is None:
            return None

        # FrameData 생성
        frame_data = FrameData(
            session_id=session_id,
            camera_role=camera_role,
            timestamp=timestamp,
            image=image
        )

        # 버퍼에 저장
        buffer = get_or_create_buffer(session_id, camera_role)
        buffer.add_frame(frame_data)

        # 프레임 수신 로그 (매 10프레임마다 출력 - 약 1초마다)
        if buffer.frame_count % 10 == 0:
            h, w = image.shape[:2]
            # FPS 계산
            if buffer.last_frame_time:
                elapsed = (datetime.now() - buffer.last_frame_time).total_seconds()
                fps = 10 / elapsed if elapsed > 0 else 0
            else:
                fps = 0
            logger.info(
                f"[Frame] 수신: session={session_id}, "
                f"camera={camera_role}, "
                f"size={w}x{h}, "
                f"total={buffer.frame_count}, "
                f"fps={fps:.1f}"
            )

        # 카메라 역할에 따른 라우팅
        if camera_role == "KIOSK":
            process_kiosk_frame(frame_data)
        elif camera_role == "MAIN_HALL":
            process_hall_frame(frame_data)
        else:
            # UNKNOWN 역할도 기본 처리 (테스트용 Publisher 등)
            process_kiosk_frame(frame_data)  # 기본적으로 KIOSK 처리

        return frame_data

    except Exception as e:
        logger.error(f"[Process] 프레임 처리 오류: {e}")
        return None


def process_kiosk_frame(frame: FrameData):
    """
    KIOSK 카메라 프레임 처리

    키오스크 카메라 영상 분석:
    - 상품 인식
    - 결제 행동 감지
    - 등

    Args:
        frame: 프레임 데이터
    """
    # 콜백이 등록되어 있으면 호출
    if _kiosk_callback:
        try:
            _kiosk_callback(frame)
        except Exception as e:
            logger.error(f"[Kiosk] 콜백 실행 오류: {e}")

    # 기본 로그 (매 100프레임마다)
    buffer = get_or_create_buffer(frame.session_id, frame.camera_role)
    if buffer.frame_count % 100 == 0:
        logger.info(f"[Kiosk] 처리 중: {frame.session_id}, frame #{buffer.frame_count}")


def process_hall_frame(frame: FrameData):
    """
    MAIN_HALL 카메라 프레임 처리

    매장 전체 카메라 영상 분석:
    - 이상 행동 감지
    - 체류 시간 분석
    - 등

    Args:
        frame: 프레임 데이터
    """
    # 콜백이 등록되어 있으면 호출
    if _hall_callback:
        try:
            _hall_callback(frame)
        except Exception as e:
            logger.error(f"[Hall] 콜백 실행 오류: {e}")

    # 기본 로그 (매 100프레임마다)
    buffer = get_or_create_buffer(frame.session_id, frame.camera_role)
    if buffer.frame_count % 100 == 0:
        logger.info(f"[Hall] 처리 중: {frame.session_id}, frame #{buffer.frame_count}")


def register_kiosk_processor(callback: Callable[[FrameData], Any]):
    """KIOSK 프레임 처리 콜백 등록"""
    global _kiosk_callback
    _kiosk_callback = callback
    logger.info("[Register] KIOSK 프로세서 등록됨")


def register_hall_processor(callback: Callable[[FrameData], Any]):
    """MAIN_HALL 프레임 처리 콜백 등록"""
    global _hall_callback
    _hall_callback = callback
    logger.info("[Register] MAIN_HALL 프로세서 등록됨")


def get_buffer_stats() -> dict:
    """모든 버퍼 상태 조회"""
    stats = {}
    for session_id, cameras in _frame_buffers.items():
        stats[session_id] = {}
        for camera_role, buffer in cameras.items():
            stats[session_id][camera_role] = {
                "total_frames": buffer.frame_count,
                "buffer_size": len(buffer.buffer),
                "last_frame_time": buffer.last_frame_time.isoformat() if buffer.last_frame_time else None
            }
    return stats


def clear_session_buffers(session_id: str):
    """세션의 모든 버퍼 초기화"""
    if session_id in _frame_buffers:
        for buffer in _frame_buffers[session_id].values():
            buffer.clear()
        del _frame_buffers[session_id]
        logger.info(f"[Buffer] 세션 버퍼 제거: {session_id}")
