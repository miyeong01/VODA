import httpx
from datetime import datetime
from typing import Optional
from app.core.config import get_settings


def send_video_start(session_id: str, camera_role: str = "MAIN_HALL") -> Optional[int]:
    """
    백엔드에 영상 녹화 시작 API 호출하여 videoId 받기
    
    Args:
        session_id: AI 세션 ID
        camera_role: 카메라 역할 (MAIN_HALL, KIOSK)
    
    Returns:
        videoId (성공 시) 또는 None (실패 시)
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/ai/videos/start"
    
    payload = {
        "sessionId": session_id,
        "startDateTime": datetime.now().isoformat(),
        "cameraRole": camera_role
    }
    
    try:
        print(f"🎬 [API] 영상 시작 알림 전송 (session: {session_id})")
        
        response = httpx.post(api_url, json=payload, timeout=10.0)
        response.raise_for_status()
        
        result = response.json()
        video_id = result.get("data", {}).get("videoId")
        
        if video_id:
            print(f"✅ [API] videoId 수신 완료: {video_id}")
            return video_id
        else:
            print(f"⚠️ [API] 응답에 videoId가 없음: {result}")
            return None
            
    except httpx.HTTPStatusError as e:
        print(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return None
    except httpx.RequestError as e:
        print(f"❌ [API] 요청 오류: {e}")
        return None
    except Exception as e:
        print(f"❌ [API] 예상치 못한 오류: {e}")
        return None


def send_theft_event(session_id: str, video_id: int, thumbnail_url: str, ai_score: int) -> Optional[int]:
    """
    백엔드에 절도 이벤트 생성 API 호출
    
    Args:
        session_id: AI 세션 ID
        video_id: Video ID (send_video_start에서 받은 값)
        thumbnail_url: S3 썸네일 객체 키
        ai_score: AI 신뢰도 점수 (0-100)
    
    Returns:
        생성된 eventId (성공 시) 또는 None (실패 시)
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/ai/events/theft"
    
    payload = {
        "sessionId": session_id,
        "videoId": video_id,
        "cameraRole": "entrance",  # 기본값 (필요시 파라미터로 받을 수 있음)
        "aiScore": ai_score,
        "startDateTime": datetime.now().isoformat(),
        "thumbnailUrl": thumbnail_url
    }
    
    try:
        print(f"🌐 [API] 절도 이벤트 전송 시작 (session: {session_id}, videoId: {video_id})")
        
        response = httpx.post(api_url, json=payload, timeout=10.0)
        response.raise_for_status()
        
        result = response.json()
        event_id = result.get("data", {}).get("eventId")
        
        if event_id:
            print(f"✅ [API] 절도 이벤트 생성 성공 (eventId: {event_id})")
            return event_id
        else:
            print(f"⚠️ [API] 응답에 eventId가 없음: {result}")
            return None
            
    except httpx.HTTPStatusError as e:
        print(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return None
    except httpx.RequestError as e:
        print(f"❌ [API] 요청 오류: {e}")
        return None
    except Exception as e:
        print(f"❌ [API] 예상치 못한 오류: {e}")
        return None


def send_video_end(video_id: int, video_url: str, duration: int) -> bool:
    """
    백엔드에 Full 영상 종료 알림 API 호출
    
    Args:
        video_id: Video ID (send_video_start에서 받은 값)
        video_url: S3 영상 객체 키
        duration: 영상 길이 (밀리초)
    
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
        print(f"🌐 [API] 영상 종료 알림 전송 (videoId: {video_id}, duration: {duration}ms)")
        
        response = httpx.post(api_url, json=payload, timeout=10.0)
        response.raise_for_status()
        
        print(f"✅ [API] 영상 종료 알림 성공")
        return True
        
    except httpx.HTTPStatusError as e:
        print(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return False
    except httpx.RequestError as e:
        print(f"❌ [API] 요청 오류: {e}")
        return False
    except Exception as e:
        print(f"❌ [API] 예상치 못한 오류: {e}")
        return False


# ==========================================
# [신규] 비동기 Backend API 함수들
# ==========================================

async def notify_video_start(session_id: str, camera_role: str) -> Optional[int]:
    """
    영상 녹화 시작 알림 (비동기)
    
    Args:
        session_id: AI 세션 ID
        camera_role: 카메라 역할 (MAIN_HALL, KIOSK)
    
    Returns:
        videoId (성공 시) 또는 None (실패 시)
    """
    settings = get_settings()
    url = f"{settings.BACKEND_URL}/ai/videos/start"
    
    payload = {
        "sessionId": session_id,
        "startDateTime": datetime.now().isoformat(),
        "cameraRole": camera_role
    }
    
    try:
        print(f"🌐 [API] 영상 시작 알림 전송 (session: {session_id})")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            video_id = result.get("data", {}).get("videoId")
            
            if video_id:
                print(f"✅ [API] 영상 시작 알림 성공 (videoId: {video_id})")
                return video_id
            else:
                print(f"⚠️ [API] 응답에 videoId가 없음: {result}")
                return None
                
    except httpx.HTTPStatusError as e:
        print(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return None
    except httpx.RequestError as e:
        print(f"❌ [API] 요청 오류: {e}")
        return None
    except Exception as e:
        print(f"❌ [API] 예상치 못한 오류: {e}")
        return None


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
    
    payload = {
        "videoId": video_id,
        "sessionId": session_id,
        "cameraRole": camera_role,
        "aiScore": ai_score,
        "startDateTime": datetime.now().isoformat()
    }
    
    try:
        print(f"🌐 [API] 절도 이벤트 전송 (videoId: {video_id})")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            event_id = result.get("data", {}).get("eventId")
            
            if event_id:
                print(f"✅ [API] 절도 이벤트 생성 성공 (eventId: {event_id})")
                return event_id
            else:
                print(f"⚠️ [API] 응답에 eventId가 없음: {result}")
                return None
                
    except httpx.HTTPStatusError as e:
        print(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return None
    except httpx.RequestError as e:
        print(f"❌ [API] 요청 오류: {e}")
        return None
    except Exception as e:
        print(f"❌ [API] 예상치 못한 오류: {e}")
        return None


async def notify_mismatch_event(video_id: int, session_id: str, items: list) -> Optional[str]:
    """
    상품 불일치 이벤트 알림 (비동기) - 추후 사용
    
    Args:
        video_id: 영상 ID
        session_id: AI 세션 ID
        items: 상품 리스트 [{"name": "콜라", "count": 2}, ...]
    
    Returns:
        analysisSessionId (성공 시) 또는 None (실패 시)
    """
    settings = get_settings()
    url = f"{settings.BACKEND_URL}/ai/events/mismatch"
    
    payload = {
        "videoId": video_id,
        "sessionId": session_id,
        "startDateTime": datetime.now().isoformat(),
        "items": items
    }
    
    try:
        print(f"🌐 [API] 불일치 이벤트 전송 (videoId: {video_id})")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            analysis_session_id = result.get("data", {}).get("analysisSessionId")
            
            if analysis_session_id:
                print(f"✅ [API] 불일치 이벤트 생성 성공")
                return analysis_session_id
            else:
                print(f"⚠️ [API] 응답에 analysisSessionId가 없음: {result}")
                return None
                
    except httpx.HTTPStatusError as e:
        print(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return None
    except httpx.RequestError as e:
        print(f"❌ [API] 요청 오류: {e}")
        return None
    except Exception as e:
        print(f"❌ [API] 예상치 못한 오류: {e}")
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
        print(f"🌐 [API] 절도 이벤트 종료 전송 (eventId: {event_id})")
        
        response = httpx.post(api_url, json=payload, timeout=10.0)
        response.raise_for_status()
        
        print(f"✅ [API] 절도 이벤트 종료 성공")
        return True
        
    except httpx.HTTPStatusError as e:
        print(f"❌ [API] HTTP 오류 ({e.response.status_code}): {e.response.text}")
        return False
    except httpx.RequestError as e:
        print(f"❌ [API] 요청 오류: {e}")
        return False
    except Exception as e:
        print(f"❌ [API] 예상치 못한 오류: {e}")
        return False
