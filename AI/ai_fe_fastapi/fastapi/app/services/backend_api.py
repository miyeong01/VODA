import httpx
import logging
from datetime import datetime
from typing import Optional
from app.core.config import get_settings
import pytz

logger = logging.getLogger(__name__)

# KST 타임존 설정
KST = pytz.timezone('Asia/Seoul')


def send_video_end(video_id: int, video_url: str, duration: int) -> bool:
    """
    백엔드에 Full 영상 종료 알림 API 호출
    
    Args:
        video_id: Video ID (send_video_start에서 받은 값)
        video_url: S3 영상 객체 키
        duration: 영상 길이 (초 단위)
    
    Returns:
        성공 여부
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/ai/videos/end"
    
    payload = {
        "videoId": video_id,
        "videoUrl": video_url,
        "duration": duration
    }
    
    try:
        # Duration을 분:초 형식으로 변환
        minutes = duration // 60
        seconds = duration % 60
        duration_str = f"{minutes}분 {seconds}초" if minutes > 0 else f"{seconds}초"
        
        logger.info(f"🌐 [API] 영상 종료 알림 전송 (videoId: {video_id}, duration: {duration_str})")
        
        response = httpx.post(api_url, json=payload, timeout=10.0)
        response.raise_for_status()
        
        logger.info(f"✅ [API] 영상 종료 알림 성공")
        return True
        
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return False
    except httpx.RequestError as e:
        logger.error(f"❌ [API] 요청 오류: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [API] 예상치 못한 오류: {e}")
        return False


# ==========================================
# [신규] 비동기 Backend API 함수들
# ==========================================

async def notify_video_start(session_id: str, camera_role: str) -> tuple[Optional[int], Optional[str]]:
    """
    영상 녹화 시작 알림 (비동기)
    
    Args:
        session_id: AI 세션 ID
        camera_role: 카메라 역할 (MAIN_HALL, KIOSK)
    
    Returns:
        (videoId, greetingVoiceUrl) 튜플
    """
    settings = get_settings()
    url = f"{settings.BACKEND_URL}/ai/videos/start"
    
    payload = {
        "sessionId": session_id,
        "startDateTime": datetime.now(KST).strftime("%Y-%m-%dT%H:%M:%S"),
        "cameraRole": camera_role
    }
    
    try:
        logger.info(f"🌐 [API] 영상 시작 알림 전송 (session: {session_id})")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            data = result.get("data", {})
            video_id = data.get("videoId")
            greeting_url = data.get("greetingVoiceUrl")
            
            if video_id:
                logger.info(f"✅ [API] 영상 시작 알림 성공 (videoId: {video_id}, greetingUrl: {greeting_url})")
                return (video_id, greeting_url)
            else:
                logger.warning(f"⚠️ [API] 응답에 videoId가 없음: {result}")
                return (None, None)
                
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return (None, None)
    except httpx.RequestError as e:
        logger.error(f"❌ [API] 요청 오류: {e}")
        return (None, None)
    except Exception as e:
        logger.error(f"❌ [API] 예상치 못한 오류: {e}")
        return (None, None)


async def notify_theft_event(video_id: int, session_id: str, camera_role: str, ai_score: int) -> Optional[int]:
    """
    절도 이벤트 알림 (비동기)
    
    Args:
        video_id: 영상 ID (notify_video_start에서 받은 값)
        session_id: AI 세션 ID
        camera_role: 카메라 역할
        ai_score: AI 신뢰도 점수 (0-100)
    
    Returns:
        eventId (성공 시) 또는 None (실패 시)
    """
    settings = get_settings()
    url = f"{settings.BACKEND_URL}/ai/events/theft"
    
    # Spring Boot LocalDateTime 형식에 맞게 변환
    start_datetime = datetime.now(KST).strftime("%Y-%m-%dT%H:%M:%S")
    
    payload = {
        "videoId": video_id,
        "sessionId": session_id,
        "cameraRole": camera_role,
        "aiScore": ai_score,
        "startDateTime": start_datetime
    }
    
    try:
        logger.info(f"🌐 [API] 절도 이벤트 전송 (videoId: {video_id})")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            if "data" in result and "eventId" in result["data"]:
                event_id = result["data"]["eventId"]
                logger.info(f"✅ [API] 절도 이벤트 생성 성공 (eventId: {event_id})")
                return event_id
            else:
                logger.warning(f"⚠️ [API] 응답에 eventId가 없음: {result}")
                return None
                
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return None
    except httpx.RequestError as e:
        logger.error(f"❌ [API] 요청 오류: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [API] 예상치 못한 오류: {e}")
        return None


async def notify_mismatch_event(video_id: int, session_id: str, store_session_id: str, items: list) -> Optional[str]:
    """
    상품 불일치 이벤트 알림 (비동기) - 추후 사용
    
    Args:
        video_id: 영상 ID
        session_id: analysisSessionId
        store_session_id: storeSessionId (Store 조회용)
        items: 상품 리스트 [{"name": "콜라", "count": 2}, ...]
    
    Returns:
        analysisSessionId (성공 시) 또는 None (실패 시)
    """
    settings = get_settings()
    url = f"{settings.BACKEND_URL}/ai/events/mismatch"
    
    # Spring Boot LocalDateTime 형식에 맞게 변환
    start_datetime = datetime.now(KST).strftime("%Y-%m-%dT%H:%M:%S")
    
    payload = {
        "videoId": video_id,
        "sessionId": session_id,
        "storeSessionId": store_session_id,
        "startDateTime": start_datetime,
        "items": items
    }
    
    try:
        logger.info(f"🌐 [API] BE에 불일치 이벤트 전송: videoId={video_id}, sessionId={session_id}, items={len(items)}개")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            if "data" in result and "analysisSessionId" in result["data"]:
                analysis_session_id = result["data"]["analysisSessionId"]
                logger.info(f"✅ [API] 불일치 이벤트 전송 성공: analysisSessionId={analysis_session_id}")
                return analysis_session_id
            else:
                logger.warning(f"⚠️ [API] 응답에 analysisSessionId가 없음: {result}")
                return None
                
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return None
    except httpx.RequestError as e:
        logger.error(f"❌ [API] 요청 오류: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [API] 예상치 못한 오류: {e}")
        return None



def send_theft_event_end(event_id: int, clip_url: str, end_time: str, thumbnail_url: str) -> bool:
    """
    백엔드에 절도 이벤트 종료 API 호출
    
    Args:
        event_id: 이벤트 ID (send_theft_event에서 받은 값)
        clip_url: S3 클립 영상 객체 키
        end_time: 종료 시간 (ISO 8601 형식)
        thumbnail_url: S3 썸네일 객체 키
    
    Returns:
        성공 여부
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/ai/events/theft/end"
    
    payload = {
        "eventId": event_id,
        "clipUrl": clip_url,
        "endDateTime": end_time,
        "thumbnailUrl": thumbnail_url
    }
    
    try:
        logger.info(f"🌐 [API] 절도 이벤트 종료 전송 (eventId: {event_id})")
        
        response = httpx.post(api_url, json=payload, timeout=10.0)
        response.raise_for_status()
        
        logger.info(f"✅ [API] 절도 이벤트 종료 성공")
        return True
        
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return False
    except httpx.RequestError as e:
        logger.error(f"❌ [API] 요청 오류: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [API] 예상치 못한 오류: {e}")
        return False


def send_mismatch_event_end(session_id: str, hall_clip_url: str, kiosk_clip_url: str, end_time: str, thumbnail_url: str) -> bool:
    """
    백엔드에 불일치 이벤트 종료 API 호출
    
    Args:
        session_id: 세션 ID
        hall_clip_url: Main Hall 클립 영상 URL
        kiosk_clip_url: Kiosk 클립 영상 URL
        end_time: 종료 시간 (ISO 8601)
        thumbnail_url: 썸네일 이미지 URL
    
    Returns:
        성공 여부
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/ai/events/mismatch/end"
    
    payload = {
        "sessionId": session_id,
        "hallClipUrl": hall_clip_url,
        "kioskClipUrl": kiosk_clip_url,
        "endDateTime": end_time,
        "thumbnailUrl": thumbnail_url
    }
    
    try:
        logger.info(f"🌐 [API] 불일치 이벤트 종료 전송 (session: {session_id})")
        
        response = httpx.post(api_url, json=payload, timeout=10.0)
        response.raise_for_status()
        
        logger.info(f"✅ [API] 불일치 이벤트 종료 성공")
        return True
        
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return False
    except httpx.RequestError as e:
        logger.error(f"❌ [API] 요청 오류: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [API] 예상치 못한 오류: {e}")
        return False


def get_session_id_by_store(store_id: int) -> Optional[str]:
    """
    백엔드에서 매장 ID로 현재 세션 ID 조회
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/sessions"  # GET /sessions?storeId={storeId}
    params = {"storeId": store_id}
    
    try:
        response = httpx.get(api_url, params=params, timeout=5.0)
        response.raise_for_status()
        result = response.json()
        
        # ResTemplate 구조 파싱: { "data": { "sessionId": "..." }, ... }
        if "data" in result and "sessionId" in result["data"]:
            return result["data"]["sessionId"]
        logger.warning(f"⚠️ [API] 세션 ID 없음: {result}")
        return None
    except Exception as e:
        logger.error(f"❌ [API] 세션 조회 실패: {e}")
        return None


def get_connection_token(session_id: str, role: str = "SUBSCRIBER") -> Optional[str]:
    """
    백엔드에서 세션 접속 토큰 발급 (POST /sessions/{sessionId}/connections)
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/sessions/{session_id}/connections"
    payload = {"role": role}
    
    try:
        response = httpx.post(api_url, json=payload, timeout=5.0)
        response.raise_for_status()
        result = response.json()
        
        # ResTemplate 구조 파싱: { "data": { "token": "..." }, ... }
        if "data" in result and "token" in result["data"]:
            return result["data"]["token"]
        logger.warning(f"⚠️ [API] 토큰 발급 실패: {result}")
        return None
    except Exception as e:
        logger.error(f"❌ [API] 토큰 요청 실패: {e}")
        return None
