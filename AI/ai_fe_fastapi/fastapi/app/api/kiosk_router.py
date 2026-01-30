"""
키오스크 API 라우터

키오스크에서 호출하는 상품 인식 및 녹화 제어 API를 제공합니다.

BE Spring Boot에서 호출하는 API 스펙:
{
    "sessionId": "store_105",
    "cameraRoles": ["KIOSK", "MAIN_HALL"]
}
"""
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/kiosk", tags=["kiosk"])

# 키오스크 거래용 녹화 인스턴스 저장소 (sessionId -> recorder)
_kiosk_recorders = {}


class KioskAnalyzeRequest(BaseModel):
    """
    키오스크 상품 분석 요청 모델
    
    BE AiProductAnalysisRequest와 동일한 스펙:
    - sessionId: 세션 ID
    - cameraRoles: 카메라 역할 리스트 ["KIOSK", "MAIN_HALL"]
    """
    sessionId: str
    cameraRoles: List[str]


class DetectedProduct(BaseModel):
    """검출된 상품 정보"""
    name: str
    count: int


class KioskAnalyzeResponse(BaseModel):
    """
    키오스크 상품 분석 응답 모델
    
    BE AiProductAnalysisResponse와 동일한 스펙
    """
    items: List[DetectedProduct]


@router.post("/analyze", response_model=KioskAnalyzeResponse)
async def analyze_products(request: KioskAnalyzeRequest):
    """
    상품 인식 + 녹화 시작 API
    
    BE에서 호출하는 엔드포인트입니다.
    
    Request Body:
    ```json
    {
        "sessionId": "store_105",
        "cameraRoles": ["KIOSK", "MAIN_HALL"]
    }
    ```
    
    Flow:
    1. KIOSK 카메라로 상품 사진 촬영
    2. AI 모델로 상품 인식
    3. KIOSK + MAIN_HALL 카메라 녹화 시작
    4. 인식된 상품 리스트 반환
    """
    from app.services.frame_processor import get_or_create_buffer
    from app.services.recording_service import FullSessionRecorder
    from app.services.session_manager import session_manager
    
    logger.info(f"[API] 상품 분석 요청: sessionId={request.sessionId}, cameras={request.cameraRoles}")
    
    try:
        # 1. KIOSK 카메라에서 최근 프레임 가져오기
        kiosk_buffer = get_or_create_buffer(request.sessionId, "KIOSK")
        recent_frames = kiosk_buffer.get_recent_frames(count=5)  # 최근 5개 프레임
        
        detected_items = []
        
            # 2. AI 모델로 상품 인식 (프레임이 있을 때만)
        if recent_frames:
            latest_frame = recent_frames[-1]
            
            logger.info(f"[API] KIOSK 프레임 획득: {latest_frame.image.shape}")
            
            # AI 모델로 상품 인식
            from app.services.product_detection_service import get_product_detection_service
            import asyncio
            
            product_service = get_product_detection_service()
            
            if product_service is not None:
                # 비동기 처리: CPU/GPU 바운드 작업을 별도 스레드에서 실행
                loop = asyncio.get_event_loop()
                try:
                    # run_in_executor를 사용하여 블로킹 방지
                    raw_results = await loop.run_in_executor(
                        None,
                        product_service.detect_products,
                        latest_frame.image
                    )
                    
                    # 결과를 Pydantic 모델로 변환
                    detected_items = [DetectedProduct(**item) for item in raw_results]
                    logger.info(f"[API] AI 상품 인식 완료: {len(detected_items)}개 상품 종류 검출")
                    
                except Exception as e:
                    logger.error(f"[API] 상품 인식 추론 실패: {e}", exc_info=True)
                    # 추론 실패 시 빈 리스트 반환
                    detected_items = []
            else:
                # 모델이 로드되지 않은 경우
                logger.warning("[API] 상품 인식 모델이 초기화되지 않았습니다. 빈 리스트 반환")
                detected_items = []
        else:
            logger.warning(f"[API] KIOSK 카메라 프레임이 없습니다: {request.sessionId}")
        
        # 3. 녹화 시작 (프레임 유무와 관계없이 항상 시작)
        if request.sessionId not in _kiosk_recorders:
            recorder = FullSessionRecorder(request.sessionId)
            # 프레임이 있으면 프레임 크기 사용, 없으면 기본값
            if recent_frames:
                h, w = recent_frames[-1].image.shape[:2]        
                recorder.start_recording(width=w, height=h, fps=30.0, request_video_id=False)
            else:
                # 기본 해상도 (나중에 프레임 수신 시 자동 조정됨)
                recorder.start_recording(width=1280, height=720, fps=30.0, request_video_id=False)
            
            _kiosk_recorders[request.sessionId] = recorder
            logger.info(f"[API] 녹화 시작: sessionId={request.sessionId}")
        else:
            logger.info(f"[API] 이미 녹화 중: sessionId={request.sessionId}")
        
        logger.info(f"[API] 상품 인식 완료: {len(detected_items)}개 상품 검출")
        
        return KioskAnalyzeResponse(items=detected_items)
        
    except Exception as e:
        logger.error(f"[API] 상품 분석 실패: {e}", exc_info=True)
        # 에러 발생 시 빈 리스트 반환 (BE는 빈 리스트도 정상 처리)
        return KioskAnalyzeResponse(items=[])


class VideoRecordRequest(BaseModel):
    """
    녹화 제어 요청 모델
    
    BE AiVideoRecordRequest와 동일한 스펙:
    - sessionId: 세션 ID
    - cameraRoles: 카메라 역할 리스트 ["KIOSK", "MAIN_HALL"]
    - action: 명령어 ("STOP")
    """
    sessionId: str
    cameraRoles: List[str]
    action: str


@router.post("/video/record", status_code=204)
async def control_video_recording(request: VideoRecordRequest):
    """
    녹화 중단 API
    
    BE에서 호출하는 엔드포인트입니다.
    
    Request Body:
    ```json
    {
        "sessionId": "store_105",
        "cameraRoles": ["KIOSK", "MAIN_HALL"],
        "action": "STOP"
    }
    ```
    
    Flow:
    1. 녹화 중단 명령 수신
    2. FullSessionRecorder.stop_recording() 호출
    3. S3 업로드 (recording_service에서 자동 처리)
    4. BE 콜백 전송 (영상 URL 전달)
    
    Response: 204 No Content
    """
    logger.info(f"[API] 녹화 제어 요청: sessionId={request.sessionId}, action={request.action}")
    
    if request.action != "STOP":
        logger.warning(f"[API] 지원하지 않는 action: {request.action}")
        return
    
    try:
        # 세션에서 recorder 가져오기
        recorder = _kiosk_recorders.get(request.sessionId)
        
        if recorder and recorder.is_recording:
            # 녹화 중단 (S3 업로드는 stop_recording 내부에서 자동 처리)
            video_path, json_path = recorder.stop_recording()
            # 녹화 종료 후 딕셔너리에서 제거
            del _kiosk_recorders[request.sessionId]
            logger.info(f"[API] 녹화 종료 완료: {video_path}")
        else:
            logger.warning(f"[API] 녹화 중이 아닙니다: {request.sessionId}")
        
        # 204 No Content 반환
        return
        
    except Exception as e:
        logger.error(f"[API] 녹화 중단 실패: {e}", exc_info=True)
        # 에러가 발생해도 204 반환 (BE는 응답을 기대하지 않음)
        return

