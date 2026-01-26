"""
AI 탐지 결과 데이터 모델

백엔드 API와 통신할 때 사용하는 데이터 모델입니다.
백엔드의 Event/EventCategory 엔티티와 호환됩니다.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field


class EventCategory(str, Enum):
    """
    이벤트 카테고리 (백엔드 EventCategory enum과 동일)
    """
    THEFT = "THEFT"           # 절도 의심
    MISMATCH = "MISMATCH"     # 상품 배치 불일치
    LONGTERM = "LONGTERM"     # 장시간 체류
    NORMAL = "NORMAL"         # 정상


class DetectedObject(BaseModel):
    """탐지된 객체 정보"""
    label: str = Field(..., description="객체 라벨 (예: person, product)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="탐지 신뢰도")
    bbox: List[float] = Field(..., description="바운딩 박스 [x1, y1, x2, y2]")


class DetectionResult(BaseModel):
    """
    AI 탐지 결과

    AI 담당자가 detector.py에서 이 모델을 사용하여
    탐지 결과를 생성합니다.
    """
    # 세션 정보
    session_id: str = Field(..., description="OpenVidu 세션 ID")
    stream_id: str = Field(..., description="스트림 ID")

    # 탐지 결과
    category: EventCategory = Field(
        default=EventCategory.NORMAL,
        description="이벤트 카테고리"
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="전체 탐지 신뢰도"
    )
    ai_message: str = Field(
        default="",
        description="AI 분석 메시지 (상세 설명)"
    )

    # 탐지된 객체들
    detected_objects: List[DetectedObject] = Field(
        default_factory=list,
        description="탐지된 객체 목록"
    )

    # 타임스탬프
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="탐지 시각"
    )
    frame_number: int = Field(
        default=0,
        description="프레임 번호"
    )

    # 스냅샷 (Base64 인코딩된 이미지)
    snapshot_base64: Optional[str] = Field(
        default=None,
        description="감지 시점의 프레임 이미지 (Base64)"
    )

    # 추가 메타데이터
    store_id: Optional[int] = Field(
        default=None,
        description="스토어 ID (백엔드 연동용)"
    )
    video_id: Optional[int] = Field(
        default=None,
        description="비디오 ID (백엔드 연동용)"
    )

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AlertRequest(BaseModel):
    """
    백엔드 알림 API 요청 모델

    백엔드 담당자가 구현할 POST /events API의 요청 형식입니다.
    """
    # 필수 필드 (백엔드 Event 엔티티 기반)
    category: EventCategory
    ai_message: str = Field(..., max_length=500)
    ai_score: int = Field(..., ge=0, le=100, description="탐지 신뢰도 (0-100)")

    # 시간 정보
    start_offset: int = Field(default=0, description="영상 내 시작 오프셋 (초)")
    end_offset: int = Field(default=0, description="영상 내 종료 오프셋 (초)")

    # 연관 정보
    store_id: int
    video_id: Optional[int] = None
    session_id: str

    # 스냅샷
    thumbnail_url: Optional[str] = None
    snapshot_base64: Optional[str] = None

    # 탐지된 상품 정보 (AiDetectionItem용)
    detected_items: List[dict] = Field(
        default_factory=list,
        description="탐지된 상품 목록 [{barcode, count, ai_count}, ...]"
    )
