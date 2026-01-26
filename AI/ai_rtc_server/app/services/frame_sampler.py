"""
프레임 샘플링 서비스

30fps 영상에서 N프레임마다 1개를 추출하여 AI 분석 파이프라인에 전달합니다.
OpenCV를 사용하여 프레임 전처리(리사이즈, 색상 변환)를 수행합니다.
"""

import asyncio
from typing import Callable, Optional, Any
from dataclasses import dataclass
from datetime import datetime

import cv2
import numpy as np
from av import VideoFrame

from app.core.config import settings


@dataclass
class SampledFrame:
    """샘플링된 프레임 데이터"""
    image: np.ndarray  # OpenCV BGR 이미지 (또는 RGB)
    session_id: str
    stream_id: str
    frame_number: int
    timestamp: datetime
    original_width: int
    original_height: int
    processed_width: int
    processed_height: int


class FrameSampler:
    """
    프레임 샘플러

    N프레임마다 1개의 프레임을 추출하고 전처리하여
    등록된 콜백으로 전달합니다.
    """

    def __init__(
        self,
        sample_every_n: int = None,
        target_width: int = None,
        target_height: int = None,
        convert_to_rgb: bool = True
    ):
        """
        Args:
            sample_every_n: N프레임마다 1개 샘플링 (기본: settings에서 가져옴)
            target_width: 출력 프레임 너비 (기본: settings에서 가져옴)
            target_height: 출력 프레임 높이 (기본: settings에서 가져옴)
            convert_to_rgb: BGR → RGB 변환 여부
        """
        self.sample_every_n = sample_every_n or settings.sample_every_n_frames
        self.target_width = target_width or settings.target_frame_width
        self.target_height = target_height or settings.target_frame_height
        self.convert_to_rgb = convert_to_rgb

        # 스트림별 프레임 카운터 (stream_id -> count)
        self._frame_counters: dict[str, int] = {}

        # 등록된 콜백
        self._callbacks: list[Callable] = []

        print(f"[FrameSampler] 초기화: "
              f"샘플링={self.sample_every_n}프레임마다, "
              f"크기={self.target_width}x{self.target_height}")

    def register_callback(self, callback: Callable):
        """
        프레임 처리 콜백 등록

        콜백 시그니처:
            async def callback(sampled_frame: SampledFrame) -> None

        AI 담당자가 detector.py에서 이 메서드로 탐지 로직을 등록합니다.
        """
        self._callbacks.append(callback)
        print(f"[FrameSampler] 콜백 등록: {callback.__name__}")

    def unregister_callback(self, callback: Callable):
        """콜백 등록 해제"""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
            print(f"[FrameSampler] 콜백 해제: {callback.__name__}")

    async def process_frame(
        self,
        frame: VideoFrame,
        session_id: str,
        stream_id: str,
        frame_count: int
    ) -> Optional[SampledFrame]:
        """
        프레임 처리 (샘플링 + 전처리)

        OpenVidu에서 수신한 프레임을 샘플링하고 전처리합니다.
        샘플링 조건을 만족하면 등록된 콜백들을 호출합니다.

        Returns:
            샘플링된 경우 SampledFrame, 아니면 None
        """
        # 샘플링 체크
        if frame_count % self.sample_every_n != 0:
            return None

        # 프레임을 numpy 배열로 변환
        img = frame.to_ndarray(format="bgr24")
        original_height, original_width = img.shape[:2]

        # 리사이즈
        if (original_width != self.target_width or
            original_height != self.target_height):
            img = cv2.resize(
                img,
                (self.target_width, self.target_height),
                interpolation=cv2.INTER_LINEAR
            )

        # RGB 변환 (선택적)
        if self.convert_to_rgb:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # SampledFrame 생성
        sampled = SampledFrame(
            image=img,
            session_id=session_id,
            stream_id=stream_id,
            frame_number=frame_count,
            timestamp=datetime.now(),
            original_width=original_width,
            original_height=original_height,
            processed_width=self.target_width,
            processed_height=self.target_height
        )

        # 로그 (100프레임마다)
        if frame_count % (self.sample_every_n * 10) == 0:
            print(f"[FrameSampler] 샘플링: 세션={session_id}, "
                  f"프레임={frame_count}, "
                  f"크기={original_width}x{original_height} → "
                  f"{self.target_width}x{self.target_height}")

        # 콜백 호출
        for callback in self._callbacks:
            try:
                await callback(sampled)
            except Exception as e:
                print(f"[FrameSampler] 콜백 오류 ({callback.__name__}): {e}")

        return sampled

    def get_stats(self) -> dict:
        """샘플러 통계 반환"""
        return {
            "sample_every_n": self.sample_every_n,
            "target_size": f"{self.target_width}x{self.target_height}",
            "registered_callbacks": len(self._callbacks),
            "convert_to_rgb": self.convert_to_rgb
        }


# 글로벌 샘플러 인스턴스
_global_sampler: Optional[FrameSampler] = None


def get_sampler() -> FrameSampler:
    """글로벌 프레임 샘플러 인스턴스 반환"""
    global _global_sampler
    if _global_sampler is None:
        _global_sampler = FrameSampler()
    return _global_sampler


def init_sampler(
    sample_every_n: int = None,
    target_width: int = None,
    target_height: int = None
) -> FrameSampler:
    """글로벌 프레임 샘플러 초기화 (커스텀 설정)"""
    global _global_sampler
    _global_sampler = FrameSampler(
        sample_every_n=sample_every_n,
        target_width=target_width,
        target_height=target_height
    )
    return _global_sampler
