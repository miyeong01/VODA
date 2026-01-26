"""
알림 서비스

AI 탐지 결과를 백엔드 API로 전송합니다.
백엔드는 Event를 생성하고 WebSocket을 통해 프론트엔드에 실시간 알림을 보냅니다.
"""

import asyncio
import base64
from datetime import datetime, timedelta
from typing import Optional
import httpx
import cv2
import numpy as np

from app.core.config import settings
from app.models.detection import DetectionResult, AlertRequest, EventCategory


class AlertService:
    """
    알림 서비스

    이상 행동 탐지 결과를 백엔드로 전송합니다.
    쿨다운을 적용하여 동일 세션에서 과도한 알림이 발생하지 않도록 합니다.
    """

    def __init__(self, cooldown_seconds: int = None):
        """
        Args:
            cooldown_seconds: 동일 세션 알림 쿨다운 (초)
        """
        self.cooldown_seconds = cooldown_seconds or settings.alert_cooldown_seconds
        self.backend_url = settings.backend_url

        # 마지막 알림 시간 (session_id -> datetime)
        self._last_alert_times: dict[str, datetime] = {}

        # 재시도 설정
        self.max_retries = 3
        self.retry_delay = 1.0  # 초

        print(f"[AlertService] 초기화: 쿨다운={self.cooldown_seconds}초, "
              f"백엔드={self.backend_url}")

    def _can_send_alert(self, session_id: str, category: EventCategory) -> bool:
        """쿨다운 체크 - 알림 전송 가능 여부"""
        # NORMAL 카테고리는 알림하지 않음
        if category == EventCategory.NORMAL:
            return False

        key = f"{session_id}:{category.value}"
        last_time = self._last_alert_times.get(key)

        if last_time is None:
            return True

        elapsed = (datetime.now() - last_time).total_seconds()
        return elapsed >= self.cooldown_seconds

    def _update_last_alert_time(self, session_id: str, category: EventCategory):
        """마지막 알림 시간 업데이트"""
        key = f"{session_id}:{category.value}"
        self._last_alert_times[key] = datetime.now()

    @staticmethod
    def encode_frame_to_base64(image: np.ndarray, quality: int = 80) -> str:
        """numpy 이미지를 Base64 JPEG로 인코딩"""
        # RGB → BGR (OpenCV는 BGR 사용)
        if len(image.shape) == 3 and image.shape[2] == 3:
            bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            bgr_image = image

        # JPEG 인코딩
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]
        _, buffer = cv2.imencode('.jpg', bgr_image, encode_params)

        # Base64 인코딩
        return base64.b64encode(buffer).decode('utf-8')

    async def send_alert(
        self,
        detection: DetectionResult,
        image: Optional[np.ndarray] = None
    ) -> bool:
        """
        탐지 결과를 백엔드로 전송

        Args:
            detection: 탐지 결과
            image: 스냅샷 이미지 (선택)

        Returns:
            전송 성공 여부
        """
        # 쿨다운 체크
        if not self._can_send_alert(detection.session_id, detection.category):
            print(f"[AlertService] 쿨다운 중 - 알림 스킵: "
                  f"세션={detection.session_id}, 카테고리={detection.category.value}")
            return False

        # 스냅샷 인코딩
        snapshot_base64 = detection.snapshot_base64
        if image is not None and snapshot_base64 is None:
            snapshot_base64 = self.encode_frame_to_base64(image)

        # API 요청 데이터 구성
        request_data = AlertRequest(
            category=detection.category,
            ai_message=detection.ai_message or f"{detection.category.value} 감지",
            ai_score=int(detection.confidence * 100),
            start_offset=0,
            end_offset=0,
            store_id=detection.store_id or 1,  # 기본값 (실제로는 세션에서 추출해야 함)
            video_id=detection.video_id,
            session_id=detection.session_id,
            snapshot_base64=snapshot_base64,
            detected_items=[]
        )

        # 백엔드 API 호출
        success = await self._post_to_backend(request_data)

        if success:
            self._update_last_alert_time(detection.session_id, detection.category)
            print(f"[AlertService] 알림 전송 성공: "
                  f"세션={detection.session_id}, "
                  f"카테고리={detection.category.value}, "
                  f"신뢰도={detection.confidence:.2f}")
        else:
            print(f"[AlertService] 알림 전송 실패: "
                  f"세션={detection.session_id}")

        return success

    async def _post_to_backend(self, request: AlertRequest) -> bool:
        """백엔드 API POST 요청 (재시도 포함)"""
        url = f"{self.backend_url}/events"

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(verify=False, timeout=30.0) as client:
                    response = await client.post(
                        url,
                        json=request.model_dump(mode="json"),
                        headers={"Content-Type": "application/json"}
                    )

                    if response.status_code in (200, 201):
                        return True

                    print(f"[AlertService] 백엔드 응답 오류: "
                          f"status={response.status_code}, "
                          f"body={response.text[:200]}")

            except httpx.TimeoutException:
                print(f"[AlertService] 백엔드 타임아웃 (시도 {attempt + 1}/{self.max_retries})")
            except httpx.ConnectError as e:
                print(f"[AlertService] 백엔드 연결 실패: {e}")
            except Exception as e:
                print(f"[AlertService] 예상치 못한 오류: {e}")

            # 재시도 대기
            if attempt < self.max_retries - 1:
                await asyncio.sleep(self.retry_delay * (attempt + 1))

        return False

    def clear_cooldown(self, session_id: str = None):
        """쿨다운 초기화"""
        if session_id:
            # 특정 세션만 초기화
            keys_to_remove = [
                k for k in self._last_alert_times.keys()
                if k.startswith(f"{session_id}:")
            ]
            for key in keys_to_remove:
                del self._last_alert_times[key]
        else:
            # 전체 초기화
            self._last_alert_times.clear()

    def get_stats(self) -> dict:
        """알림 서비스 통계"""
        return {
            "cooldown_seconds": self.cooldown_seconds,
            "backend_url": self.backend_url,
            "active_cooldowns": len(self._last_alert_times)
        }


# 글로벌 인스턴스
_alert_service: Optional[AlertService] = None


def get_alert_service() -> AlertService:
    """글로벌 알림 서비스 인스턴스 반환"""
    global _alert_service
    if _alert_service is None:
        _alert_service = AlertService()
    return _alert_service


async def send_alert(detection: DetectionResult, image: np.ndarray = None) -> bool:
    """
    편의 함수: 탐지 결과 알림 전송

    AI 담당자가 detector.py에서 사용할 수 있는 간단한 인터페이스입니다.

    Example:
        from app.services.alert_service import send_alert
        from app.models.detection import DetectionResult, EventCategory

        result = DetectionResult(
            session_id="session-123",
            stream_id="stream-456",
            category=EventCategory.THEFT,
            confidence=0.95,
            ai_message="절도 의심 행동 감지"
        )
        await send_alert(result, frame_image)
    """
    service = get_alert_service()
    return await service.send_alert(detection, image)
