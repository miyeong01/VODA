"""
KIOSK 상품 분석 API 라우터

Spring 백엔드의 AiServerService.analyzeProducts()에서 호출하는 API입니다.
KIOSK 카메라에서 캡처한 프레임을 분석하여 상품 목록을 반환합니다.
"""

import asyncio
from datetime import datetime
from typing import Optional, List, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import numpy as np

router = APIRouter()


# ============================================================
# Request/Response 모델
# ============================================================

class ProductAnalysisRequest(BaseModel):
    """상품 분석 요청"""
    sessionId: str = Field(..., description="OpenVidu 세션 ID")
    cameraRole: str = Field(default="KIOSK", description="카메라 역할")


class DetectedItem(BaseModel):
    """탐지된 상품"""
    barcode: str
    name: str = ""
    count: int = 1
    confidence: float = 1.0


class ProductAnalysisResponse(BaseModel):
    """상품 분석 응답"""
    sessionId: str
    items: List[DetectedItem] = []
    message: str = ""
    capturedAt: str = ""


# ============================================================
# 상품 분석 콜백 (AI 담당자가 구현)
# ============================================================

# AI 분석 콜백 저장
_product_detector_callback = None


def register_product_detector(callback):
    """
    상품 인식 AI 콜백 등록

    AI 담당자가 detector.py에서 호출하여 상품 인식 로직을 등록합니다.

    콜백 시그니처:
        async def detector(image: np.ndarray) -> List[DetectedItem]

    Example:
        from app.api.kiosk_router import register_product_detector

        async def my_product_detector(image):
            # YOLO 또는 커스텀 모델로 상품 탐지
            results = model(image)
            items = []
            for det in results:
                items.append(DetectedItem(
                    barcode=det.barcode,
                    name=det.name,
                    count=det.count,
                    confidence=det.confidence
                ))
            return items

        register_product_detector(my_product_detector)
    """
    global _product_detector_callback
    _product_detector_callback = callback
    print(f"[KioskRouter] 상품 인식 AI 등록됨: {callback.__name__}")


async def _default_product_detector(image: np.ndarray) -> List[DetectedItem]:
    """
    기본 상품 탐지기 (더미)

    AI 담당자가 실제 모델을 구현하기 전에 테스트용으로 사용합니다.
    """
    print(f"[KioskRouter] 더미 상품 탐지 실행: 이미지 크기 {image.shape if image is not None else 'None'}")

    # 더미 응답 - 실제로는 YOLO 등의 모델 결과 반환
    return [
        DetectedItem(
            barcode="8801234567890",
            name="테스트 상품 1",
            count=2,
            confidence=0.95
        ),
        DetectedItem(
            barcode="8809876543210",
            name="테스트 상품 2",
            count=1,
            confidence=0.88
        )
    ]


# ============================================================
# 세션별 캡처 프레임 저장소 (analysis_router에서 공유)
# ============================================================

# 다른 모듈에서 캡처된 프레임 가져오기
def get_captured_frame(session_id: str, camera_role: str = "KIOSK"):
    """캡처된 프레임 가져오기"""
    try:
        from app.api.analysis_router import captured_frames
        if session_id in captured_frames:
            return captured_frames[session_id].get(camera_role)
    except ImportError:
        pass
    return None


def get_active_client(session_id: str):
    """활성 클라이언트 가져오기"""
    try:
        from app.api.analysis_router import active_clients
        return active_clients.get(session_id)
    except ImportError:
        pass
    return None


# ============================================================
# API 엔드포인트
# ============================================================

@router.post("/analyze", response_model=ProductAnalysisResponse)
async def analyze_products(request: ProductAnalysisRequest):
    """
    상품 분석 API

    Spring 백엔드의 AiServerService.analyzeProducts()에서 호출합니다.

    1. 해당 세션의 KIOSK 카메라에서 최신 프레임을 가져옵니다.
    2. AI 모델로 상품을 인식합니다.
    3. 탐지된 상품 목록을 반환합니다.
    """
    session_id = request.sessionId
    camera_role = request.cameraRole

    print(f"\n{'='*60}")
    print(f"[Kiosk API] 상품 분석 요청")
    print(f"  - Session ID: {session_id}")
    print(f"  - Camera Role: {camera_role}")
    print(f"{'='*60}")

    # 세션 연결 확인
    client = get_active_client(session_id)
    if not client or not client.connected:
        raise HTTPException(
            status_code=404,
            detail=f"세션 {session_id}이 연결되어 있지 않습니다. 먼저 /analysis/start를 호출하세요."
        )

    # 최신 캡처 프레임 가져오기
    frame_data = get_captured_frame(session_id, camera_role)

    if not frame_data:
        print(f"[Kiosk API] 캡처된 프레임 없음 - 더미 분석 수행")
        # 프레임이 없어도 더미 응답 반환 (테스트용)
        image = None
        captured_at = datetime.now().isoformat()
    else:
        frame = frame_data["frame"]
        # VideoFrame을 numpy 배열로 변환
        try:
            image = frame.to_ndarray(format="bgr24")
        except:
            image = None
        captured_at = frame_data["captured_at"].isoformat()

    # AI 상품 탐지 실행
    detector = _product_detector_callback or _default_product_detector
    try:
        items = await detector(image)
    except Exception as e:
        print(f"[Kiosk API] 상품 탐지 오류: {e}")
        items = []

    print(f"[Kiosk API] 상품 분석 완료: {len(items)}개 탐지")

    return ProductAnalysisResponse(
        sessionId=session_id,
        items=items,
        message=f"{len(items)}개 상품 탐지됨",
        capturedAt=captured_at
    )


@router.get("/status/{session_id}")
async def get_kiosk_status(session_id: str):
    """KIOSK 카메라 상태 조회"""
    client = get_active_client(session_id)
    frame_data = get_captured_frame(session_id, "KIOSK")

    return {
        "sessionId": session_id,
        "connected": client is not None and client.connected,
        "hasFrame": frame_data is not None,
        "lastCaptureAt": frame_data["captured_at"].isoformat() if frame_data else None,
        "frameCount": frame_data["frame_count"] if frame_data else 0
    }
