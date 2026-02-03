"""
키오스크 API 라우터

키오스크에서 호출하는 상품 인식 및 녹화 제어 API를 제공합니다.

BE Spring Boot에서 호출하는 API 스펙:
{
    "sessionId": "store_105",
    "cameraRoles": ["KIOSK", "MAIN_HALL"]
}
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from app.services.backend_api import notify_video_start
from app.services.s3_service import upload_mismatch_session_and_notify
from app.services.backend_api import notify_mismatch_event
from app.services.session_manager import SessionAIState
from app.services.product_pipeline import run_product_pipeline
from app.services.frame_processor import get_or_create_buffer
from app.services.recording_service import FullSessionRecorder
from app.services.session_manager import session_manager

import logging
import asyncio
import threading

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/kiosk", tags=["kiosk"])


class KioskAnalyzeRequest(BaseModel):
    """
    키오스크 상품 분석 요청 모델
    
    BE AiProductAnalysisRequest와 동일한 스펙:
    - session Id: 분석 세션 ID
    - storeSessionId: 매장 세션 ID (카메라 찾기용)
    - cameraRoles: 카메라 역할 리스트 ["KIOSK", "MAIN_HALL"]
    """
    sessionId: str
    storeSessionId: str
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

    
    logger.info(f"[API] 상품 분석 요청: sessionId={request.sessionId}, cameras={request.cameraRoles}")
    
    try:
        # 1. session_manager에서 state 가져오기 (없으면 자동 생성)
        from app.services.session_manager import session_manager
        
        state = session_manager.get_session_by_id(request.sessionId)
        if not state:
            logger.warning(f"[API] SessionAIState가 없어서 새로 생성: sessionId={request.sessionId}")
            # 임시 client_id 생성 (hash 사용)
            temp_client_id = hash(request.sessionId) % (10**8)
            # SessionAIState 생성
            state = SessionAIState(request.sessionId)
            state.camera_role = "MAIN_HALL"
            # SessionManager에 등록 (내부 구조에 맞춰)
            session_key = f"{temp_client_id}_MAIN_HALL"
            session_manager._active_sessions[session_key] = state
            session_manager._session_id_map[request.sessionId] = temp_client_id
            logger.info(f"[API] 세션 등록 완료: client_id={temp_client_id}, key={session_key}")
        
        detected_items = []
        kiosk_video_id = None  # KIOSK 카메라의 videoId 저장
        
        # ========== 1. 녹화 시작 & videoId 받기 ==========
        state = session_manager.get_session_by_id(request.sessionId)
        if not state:
            logger.error(f"[API] SessionAIState를 찾을 수 없음: sessionId={request.sessionId}")
            return KioskAnalyzeResponse(items=detected_items)
        
        
        # 각 카메라별로 클립 녹화 시작
        for camera_role in request.cameraRoles:
            # storeSessionId로 실제 프레임을 받는 state 조회
            camera_state = session_manager.get_session_by_id(request.storeSessionId, camera_role=camera_role)
            
            if not camera_state:
                logger.warning(f"[API] {camera_role} state를 찾을 수 없음, 녹화 생략")
                continue
            
            # 이미 녹화 중이면 스킵
            if camera_state.kiosk_clip_recorders[camera_role] is not None:
                logger.info(f"[API] 이미 녹화 중: camera={camera_role}")
                continue
            
            # ⚠️ Mismatch 클립은 Video 생성하지 않음 (Event만 생성)
            # Backend API 호출 생략
            video_id = None
            
            # FullSessionRecorder 생성 및 녹화 시작
            recorder = FullSessionRecorder(f"{request.sessionId}_{camera_role}_mismatch")
            
            # 프레임 크기 결정
            if camera_role == "KIOSK" and camera_state.latest_kiosk_frame is not None:
                # KIOSK 카메라는 latest_kiosk_frame 사용
                h, w = camera_state.latest_kiosk_frame.shape[:2]
                recorder.start_recording(width=w, height=h, fps=30.0, video_id=None)
            else:
                # MAIN_HALL 또는 프레임 없을 때는 기본 해상도
                recorder.start_recording(width=1280, height=720, fps=30.0, video_id=None)
            
            # storeSessionId state에 저장 (프레임을 받을 수 있도록)
            camera_state.kiosk_clip_recorders[camera_role] = recorder
            logger.info(f"[API] 미결제 클립 녹화 시작: sessionId={request.sessionId}, camera={camera_role}")

        # ========== AI 차단 플래그 켜기 (결제 시작) ==========
        session_manager.set_payment_in_progress(request.storeSessionId, True)
        logger.info(f"🛑 [AI 차단] 결제 시작으로 AI 절도 감지 중단: storeSessionId={request.storeSessionId}")
        
        
        # ========== Full Video의 videoId 가져오기 ==========
        # Mismatch Event는 Full Video에 연결됨 (Full Video는 MAIN_HALL 카메라)
        full_video_state = session_manager.get_session_by_id(request.storeSessionId, camera_role="MAIN_HALL")
        if full_video_state and full_video_state.full_recorder:
            kiosk_video_id = full_video_state.full_recorder.video_id
            logger.info(f"✅ [API] Full Video ID 사용: {kiosk_video_id}")
        else:
            logger.warning(f"⚠️ [API] Full Video ID를 찾을 수 없음")
        
        # ========== 2. AI 모델로 상품 인식 ==========
        # 프레임은 storeSessionId + KIOSK 카메라로 저장되므로 정확히 조회
        frame_state = session_manager.get_session_by_id(request.storeSessionId, camera_role="KIOSK")
        
        if frame_state and frame_state.latest_kiosk_frame is not None and frame_state.frame_timestamp is not None:
            # 프레임 유효성 검증 (5초 이상 오래된 프레임 거부)
            import time
            frame_age = time.monotonic() - frame_state.frame_timestamp
            
            if frame_age > 5.0:
                logger.warning(f"[API] 프레임이 너무 오래됨 ({frame_age:.1f}초). 새 프레임 필요.")
                # 오래된 프레임 제거
                frame_state.latest_kiosk_frame = None
                frame_state.frame_timestamp = None
            else:
                logger.info(f"[API] KIOSK 프레임 획득: {frame_state.latest_kiosk_frame.shape} (age: {frame_age:.1f}초)")
            
            # AI 모델로 상품 인식 (product_pipeline 사용)
            # 비동기 처리: CPU/GPU 바운드 작업을 별도 스레드에서 실행
            loop = asyncio.get_event_loop()
            try:
                # product_pipeline을 통한 상품 인식
                product_result = await loop.run_in_executor(
                    None,
                    run_product_pipeline,
                    frame_state.latest_kiosk_frame,
                    state
                )
                
                # 결과를 Pydantic 모델로 변환
                detected_items = [DetectedProduct(**item) for item in product_result.get("products", [])]
                
                # 🔵 AI 감지 상품 로그 (명확하게 표시)
                if detected_items:
                    detected_summary = ", ".join([f"{item.name}({item.count}개)" for item in detected_items])
                    logger.info(f"🤖 [AI 감지] {detected_summary}")
                else:
                    logger.info("🤖 [AI 감지] 상품 없음")
                
                # ========== 3. Backend에 인식 결과 전송 (videoId 포함) ==========
                if kiosk_video_id:
                    items_payload = [{"name": item.name, "count": item.count} for item in detected_items]
                    await notify_mismatch_event(
                        video_id=kiosk_video_id,
                        session_id=request.sessionId,  # analysisSessionId
                        store_session_id=request.storeSessionId,  # storeSessionId
                        items=items_payload
                    )
                
            except Exception as e:
                logger.error(f"[API] 상품 인식 추론 실패: {e}", exc_info=True)
                # 추론 실패 시 빈 리스트 반환
                detected_items = []
            
            # ✅ 상품 인식 완료 후 프레임 및 타임스탬프 초기화 (재사용 방지)
            frame_state.latest_kiosk_frame = None
            frame_state.frame_timestamp = None
            logger.debug("[API] 프레임 및 타임스탬프 초기화 완료 (재사용 방지)")
        else:
            logger.warning(f"[API] KIOSK 카메라 최신 프레임이 없습니다: storeSessionId={request.storeSessionId}")
            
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
    sessionId: str  # analysisSessionId
    storeSessionId: str = ""  # storeSessionId (Store 조회용)
    hasMismatch: bool = False
class PaymentCancelRequest(BaseModel):
    """결제 취소 요청 모델"""
    storeSessionId: str  # OpenVidu sessionId (AI 절도 탐지 재개용)


@router.post("/payment/cancel")
async def cancel_payment(request: PaymentCancelRequest):
    """
    결제 취소 (뒤로가기) 시 AI 절도 탐지 재개
    
    - 고객이 결제 화면에서 뒤로가기 클릭
    - AI 절도 탐지 플래그를 False로 변경하여 재개
    """
    try:
        # AI 차단 플래그 끄기 (절도 탐지 재개)
        session_manager.set_payment_in_progress(request.storeSessionId, False)
        logger.info(f"✅ [AI 재개] 결제 취소로 AI 절도 감지 재개: storeSessionId={request.storeSessionId}")
        
        return {"message": "AI theft detection resumed", "storeSessionId": request.storeSessionId}
    
    except Exception as e:
        logger.error(f"[API] 결제 취소 처리 실패: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to cancel payment: {str(e)}")




class VideoRecordRequest(BaseModel):
    """
    녹화 제어 요청 모델
    
    BE AiVideoStopRequest와 동일한 스펙:
    - sessionId: 세션 ID
    - hasMismatch: 불일치 여부 (선택, 기본값 False)
    """
    sessionId: str  # analysisSessionId
    storeSessionId: str = ""  # storeSessionId (Store 조회용)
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
        # Mismatch 여부에 따라 Upload 방식 결정
        auto_upload = request.hasMismatch  # ✅ Mismatch가 있을 때만 S3 업로드
        
        hall_info = {}
        kiosk_info = {}
        
        # 각 카메라별로 녹화 중단
        target_roles = ["MAIN_HALL", "KIOSK"]
        
        for camera_role in target_roles:
            # ✅ 각 카메라별로 state 조회
            camera_state = session_manager.get_session_by_id(request.storeSessionId, camera_role=camera_role)
            
            if not camera_state:
                logger.warning(f"[API] {camera_role} state를 찾을 수 없음: storeSessionId={request.storeSessionId}")
                continue
            
            recorder = camera_state.kiosk_clip_recorders.get(camera_role)
            
            if recorder and recorder.is_recording:
                # videoId를 stop 전에 미리 저장
                saved_video_id = recorder.video_id
                
                # 녹화 중단 (videoId 전달)
                video_path, json_path = recorder.stop_recording(auto_upload=auto_upload, video_id=saved_video_id)
                
                # Mismatch 처리를 위해 정보 저장
                if request.hasMismatch:
                    if camera_role == "MAIN_HALL":
                        hall_info = {"v": video_path, "j": json_path, "id": saved_video_id}
                    elif camera_role == "KIOSK":
                        kiosk_info = {"v": video_path, "j": json_path, "id": saved_video_id}

                # 레코더 제거
                camera_state.kiosk_clip_recorders[camera_role] = None
                logger.info(f"[API] 미결제 클립 녹화 종료: sessionId={request.sessionId}, camera={camera_role}, path={video_path}")
            else:
                logger.warning(f"[API] 녹화 중이 아닙니다: sessionId={request.sessionId}, camera={camera_role}")

        
        # Mismatch인 경우: 커스텀 업로드 및 알림 스레드 시작
        if request.hasMismatch and hall_info and kiosk_info:

            
            threading.Thread(
                target=upload_mismatch_session_and_notify,
                args=(
                    hall_info["v"], hall_info["j"], hall_info["id"],
                    kiosk_info["v"], kiosk_info["j"], kiosk_info["id"],
                    request.sessionId,  # analysisSessionId
                    request.storeSessionId  # storeSessionId (Store 조회용)
                )
            ).start()
        
        # 204 No Content 반환
        return
        
    except Exception as e:
        logger.error(f"[API] 녹화 중단 실패: {e}", exc_info=True)
        return
