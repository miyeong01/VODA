import httpx
from datetime import datetime
from typing import Optional
from app.core.config import get_settings


def send_theft_event(session_id: str, thumbnail_url: str, ai_score: int) -> Optional[int]:
    """
    백엔드에 절도 이벤트 생성 API 호출
    
    Args:
        session_id: AI 세션 ID
        thumbnail_url: S3 썸네일 객체 키
        ai_score: AI 신뢰도 점수 (0-100)
    
    Returns:
        생성된 eventId (성공 시) 또는 None (실패 시)
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/ai/events/theft"
    
    payload = {
        "sessionId": session_id,
        "cameraRole": "entrance",  # 기본값 (필요시 파라미터로 받을 수 있음)
        "aiScore": ai_score,
        "startDateTime": datetime.now().isoformat(),
        "thumbnailUrl": thumbnail_url
    }
    
    try:
        print(f"🌐 [API] 절도 이벤트 전송 시작 (session: {session_id})")
        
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


def send_video_end(session_id: str, video_url: str) -> bool:
    """
    백엔드에 Full 영상 종료 알림 API 호출
    
    Args:
        session_id: AI 세션 ID
        video_url: S3 영상 객체 키
    
    Returns:
        성공 여부
    """
    settings = get_settings()
    api_url = f"{settings.BACKEND_URL}/ai/videos/end"
    
    payload = {
        "sessionId": session_id,
        "videoUrl": video_url
    }
    
    try:
        print(f"🌐 [API] 영상 종료 알림 전송 (session: {session_id})")
        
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
