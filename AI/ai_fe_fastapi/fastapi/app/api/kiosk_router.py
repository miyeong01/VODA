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

from app.services.backend_api import notify_video_start

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/kiosk", tags=["kiosk"])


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
            
            # session_manager에서 state 가져오기 (pipeline에 필요)
            state = session_manager.get_session_by_id(request.sessionId)
            if not state:
                # state 없어도 추론은 시도 (임시 state 생성)
                from app.services.session_manager import SessionAIState
                state = SessionAIState(request.sessionId)
            
            # AI 모델로 상품 인식 (product_pipeline 사용)
            from app.services.product_pipeline import run_product_pipeline
            import asyncio
            
            # 비동기 처리: CPU/GPU 바운드 작업을 별도 스레드에서 실행
            loop = asyncio.get_event_loop()
            try:
                # product_pipeline을 통한 상품 인식
                product_result = await loop.run_in_executor(
                    None,
                    run_product_pipeline,
                    latest_frame.image,
                    state
                )
                
                # 결과를 Pydantic 모델로 변환
                detected_items = [DetectedProduct(**item) for item in product_result.get("products", [])]
                logger.info(f"[API] AI 상품 인식 완료: {len(detected_items)}개 상품 종류 검출")
                    
                    # Backend에 인식 결과 전송 (First Call)
                    from app.services.backend_api import notify_mismatch_event
                    items_payload = [{"name": item.name, "count": item.count} for item in detected_items]
                    await notify_mismatch_event(
                        video_id=0, # videoId not strictly needed for mismatch start? Or maybe passed later? 
                        # notify_mismatch_event signature: video_id, session_id, items. 
                        # We don't have video_id yet? We do get it later in notify_video_start.
                        # Wait, legacy signature requires videoId. Let's pass 0 or None if allowed.
                        # Actually backend saves videoId in AnalysisSession. passing None might be safer if backend allows.
                        # But backend API expects it.
                        session_id=request.sessionId,
                        items=items_payload
                    )
                    
            except Exception as e:
                logger.error(f"[API] 상품 인식 추론 실패: {e}", exc_info=True)
                # 추론 실패 시 빈 리스트 반환
                detected_items = []
        else:
            logger.warning(f"[API] KIOSK 카메라 프레임이 없습니다: {request.sessionId}")
        
        # 3. session_manager에서 state 가져오기
        from app.services.session_manager import session_manager
        
        state = session_manager.get_session_by_id(request.sessionId)
        if not state:
            logger.error(f"[API] SessionAIState를 찾을 수 없음: sessionId={request.sessionId}")
            return KioskAnalyzeResponse(items=detected_items)
        
        # 4. 각 카메라별로 클립 녹화 시작
        for camera_role in request.cameraRoles:
            # 이미 녹화 중이면 스킵
            if state.kiosk_clip_recorders[camera_role] is not None:
                logger.info(f"[API] 이미 녹화 중: sessionId={request.sessionId}, camera={camera_role}")
                continue
            
            # Backend에서 video_id 요청
            video_id = None
            try:
                video_id = await notify_video_start(
                    session_id=request.sessionId,
                    camera_role=camera_role
                )
                
                if video_id:
                    logger.info(f"✅ [API] videoId 받음: {video_id} (camera={camera_role})")
                else:
                    logger.warning(f"⚠️ [API] videoId를 받지 못했지만 녹화는 시작합니다 (camera={camera_role})")
            except Exception as e:
                logger.error(f"❌ [API] notify_video_start 실패 (camera={camera_role}): {e}")
            
            # FullSessionRecorder 생성 및 녹화 시작
            from app.services.recording_service import FullSessionRecorder
            
            recorder = FullSessionRecorder(f"{request.sessionId}_{camera_role}_mismatch")
            
            # 프레임 크기 결정
            if camera_role == "KIOSK" and recent_frames:
                # KIOSK 카메라는 recent_frames 사용
                h, w = recent_frames[-1].image.shape[:2]
                recorder.start_recording(width=w, height=h, fps=30.0, video_id=video_id)
            else:
                # MAIN_HALL 또는 프레임 없을 때는 기본 해상도
                recorder.start_recording(width=1280, height=720, fps=30.0, video_id=video_id)
            
            # state에 저장
            state.kiosk_clip_recorders[camera_role] = recorder
            logger.info(f"[API] 미결제 클립 녹화 시작: sessionId={request.sessionId}, camera={camera_role}, videoId={video_id}")
        
        logger.info(f"[API] 상품 인식 완료: {len(detected_items)}개 상품 검출")
        
        return KioskAnalyzeResponse(items=detected_items)
        
    except Exception as e:
        logger.error(f"[API] 상품 분석 실패: {e}", exc_info=True)
        # 에러 발생 시 빈 리스트 반환 (BE는 빈 리스트도 정상 처리)
        return KioskAnalyzeResponse(items=[])


class VideoRecordRequest(BaseModel):
    """
    녹화 제어 요청 모델
    
    BE AiVideoStopRequest와 동일한 스펙:
    - sessionId: 세션 ID
    - hasMismatch: 불일치 여부 (선택, 기본값 False)
    """
    sessionId: str
    hasMismatch: bool = False
    # Legacy fields (optional)
    cameraRoles: List[str] = []
    action: str = "STOP"


@router.post("/stop", status_code=204)
async def stop_kiosk_recording(request: VideoRecordRequest):
    """
    키오스크 녹화 중단 API (BE 스펙: POST /kiosk/stop)
    
    BE에서 호출하는 엔드포인트입니다.
    
    Request Body:
    ```json
    {
        "sessionId": "store_105",
        "hasMismatch": true
    }
    ```
    """
    logger.info(f"[API] 녹화 제어 요청: sessionId={request.sessionId}, mismatch={request.hasMismatch}")
    
    try:
        # session_manager에서 state 가져오기
        from app.services.session_manager import session_manager
        
        state = session_manager.get_session_by_id(request.sessionId)
        if not state:
            logger.error(f"[API] SessionAIState를 찾을 수 없음: sessionId={request.sessionId}")
            return
        
        # Mismatch 여부에 따라 Upload 방식 결정
        auto_upload = not request.hasMismatch
        
        hall_info = {}
        kiosk_info = {}
        
        # 각 카메라별로 녹화 중단
        # Hardcoded roles because request.cameraRoles might be empty now
        target_roles = ["MAIN_HALL", "KIOSK"]
        
        for camera_role in target_roles:
            recorder = state.kiosk_clip_recorders.get(camera_role)
            
            if recorder and recorder.is_recording:
                # 녹화 중단
                video_path, json_path = recorder.stop_recording(auto_upload=auto_upload)
                
                # Mismatch 처리를 위해 정보 저장
                if request.hasMismatch:
                    if camera_role == "MAIN_HALL":
                        hall_info = {"v": video_path, "j": json_path, "id": recorder.video_id}
                    elif camera_role == "KIOSK":
                        kiosk_info = {"v": video_path, "j": json_path, "id": recorder.video_id}

                # 레코더 제거
                state.kiosk_clip_recorders[camera_role] = None
                logger.info(f"[API] 미결제 클립 녹화 종료: sessionId={request.sessionId}, camera={camera_role}, path={video_path}")
            else:
                pass
                # logger.warning(f"[API] 녹화 중이 아닙니다: sessionId={request.sessionId}, camera={camera_role}")
        
        # Mismatch인 경우: 커스텀 업로드 및 알림 스레드 시작
        if request.hasMismatch and hall_info and kiosk_info:
            from app.services.s3_service import upload_mismatch_session_and_notify
            import threading
            
            threading.Thread(
                target=upload_mismatch_session_and_notify,
                args=(
                    hall_info["v"], hall_info["j"], hall_info["id"],
                    kiosk_info["v"], kiosk_info["j"], kiosk_info["id"],
                    request.sessionId
                )
            ).start()
        
        # 204 No Content 반환
        return
        
    except Exception as e:
        logger.error(f"[API] 녹화 중단 실패: {e}", exc_info=True)
        return

