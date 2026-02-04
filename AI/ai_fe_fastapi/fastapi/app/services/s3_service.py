import boto3
import os
import logging
import threading
import asyncio
from datetime import datetime
from typing import Optional, Dict
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import get_settings
from app.services.backend_api import notify_theft_event

logger = logging.getLogger(__name__)

# 글로벌 S3 클라이언트 (싱글톤 패턴)
_s3_client = None
_s3_lock = threading.Lock()


def init_s3_client():
    """
    S3 클라이언트 초기화 (서버 시작 시 한 번만 호출)
    """
    global _s3_client
    
    if _s3_client is not None:
        return _s3_client
    
    with _s3_lock:
        if _s3_client is None:
            settings = get_settings()
            
            try:
                _s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION
                )
                logger.info(f"✅ [S3] 클라이언트 초기화 완료 (Region: {settings.AWS_REGION})")
            except Exception as e:
                logger.error(f"❌ [S3] 클라이언트 초기화 실패: {e}")
                raise
    
    return _s3_client


def upload_file_to_s3(file_path: str, s3_key: str, content_type: str = "application/octet-stream") -> Optional[str]:
    """
    로컬 파일을 S3에 업로드
    
    Args:
        file_path: 업로드할 로컬 파일 경로
        s3_key: S3 객체 키 (예: "full/uuid_session_1.mp4")
        content_type: MIME 타입
    
    Returns:
        업로드 성공 시 S3 객체 키, 실패 시 None
    """
    settings = get_settings()
    client = init_s3_client()
    
    if not os.path.exists(file_path):
        logger.error(f"❌ [S3] 파일이 존재하지 않음: {file_path}")
        return None
    
    try:
        file_size = os.path.getsize(file_path)
        logger.info(f"☁️ [S3] 업로드 시작: {os.path.basename(file_path)} ({file_size / 1024 / 1024:.2f} MB)")
        
        client.upload_file(
            file_path,
            settings.AWS_S3_BUCKET,
            s3_key,
            ExtraArgs={'ContentType': content_type}
        )
        
        logger.info(f"✅ [S3] 업로드 완료: {s3_key}")
        return s3_key
        
    except (BotoCoreError, ClientError) as e:
        logger.error(f"❌ [S3] 업로드 실패: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [S3] 예상치 못한 오류: {e}")
        return None


def upload_full_session(video_path: str, json_path: str, session_id: str) -> Dict[str, Optional[str]]:
    """
    Full 세션 녹화 영상 + 메타데이터 JSON을 S3에 업로드
    
    Args:
        video_path: 영상 파일 경로
        json_path: JSON 메타데이터 경로
        session_id: 세션 ID
    
    Returns:
        {"video_key": str, "json_key": str} 또는 실패 시 None 포함
    """
    import uuid
    
    # S3 키 생성 (백엔드 S3Purpose.FULL 규칙: "full/uuid_filename")
    video_filename = os.path.basename(video_path)
    json_filename = os.path.basename(json_path)
    
    video_s3_key = f"full/{uuid.uuid4()}_{video_filename}"
    json_s3_key = f"full/{uuid.uuid4()}_{json_filename}"
    
    logger.info(f"📦 [S3] Full 세션 업로드 시작 (session_id: {session_id})")
    
    # 영상 업로드
    video_result = upload_file_to_s3(video_path, video_s3_key, "video/mp4")
    
    # JSON 메타데이터 업로드
    json_result = upload_file_to_s3(json_path, json_s3_key, "application/json")
    
    result = {
        "video_key": video_result,
        "json_key": json_result
    }
    
    if video_result and json_result:
        logger.info(f"✅ [S3] Full 세션 업로드 완료")
    else:
        logger.warning(f"⚠️ [S3] Full 세션 업로드 일부 실패")
    
    return result


def upload_clip_with_thumbnail(clip_path: str, thumbnail_path: str) -> Dict[str, Optional[str]]:
    """
    절도 감지 클립 영상 + 썸네일 이미지를 S3에 업로드
    
    Args:
        clip_path: 클립 영상 파일 경로
        thumbnail_path: 썸네일 이미지 경로
    
    Returns:
        {"clip_key": str, "thumbnail_key": str} 또는 실패 시 None 포함
    """
    import uuid
    
    clip_filename = os.path.basename(clip_path)
    thumbnail_filename = os.path.basename(thumbnail_path)
    
    # S3 키 생성 (백엔드 규칙: "clip/uuid_filename", "thumbnail/uuid_filename")
    clip_s3_key = f"clip/{uuid.uuid4()}_{clip_filename}"
    thumbnail_s3_key = f"thumbnail/{uuid.uuid4()}_{thumbnail_filename}"
    
    logger.info(f"🚨 [S3] 절도 클립 업로드 시작")
    
    # 클립 영상 업로드
    clip_result = upload_file_to_s3(clip_path, clip_s3_key, "video/mp4")
    
    # 썸네일 이미지 업로드
    thumbnail_result = upload_file_to_s3(thumbnail_path, thumbnail_s3_key, "image/jpeg")
    
    result = {
        "clip_key": clip_result,
        "thumbnail_key": thumbnail_result
    }
    
    if clip_result and thumbnail_result:
        logger.info(f"✅ [S3] 절도 클립 업로드 완료")
    else:
        logger.warning(f"⚠️ [S3] 절도 클립 업로드 일부 실패")
    
    return result


# ========================================
# 비동기 업로드 래퍼 함수 (threading 사용)
# ========================================

def upload_full_session_async(video_path: str, json_path: str, session_id: str, video_id: int, duration: int):
    """
    Full 세션 업로드 + 백엔드 API 호출 (비동기)
    recording_service.py의 stop_recording()에서 호출
    """
    from app.services.backend_api import send_video_end
    
    try:
        # S3 업로드
        result = upload_full_session(video_path, json_path, session_id)
        
        # 백엔드 API 호출 (영상 종료 알림)
        if result.get("video_key"):
            send_video_end(video_id, result["video_key"], duration)
        else:
            logger.warning(f"⚠️ [S3] 영상 업로드 실패로 백엔드 API 호출 생략")
            
    except Exception as e:
        logger.error(f"❌ [S3] Full 세션 비동기 업로드 오류: {e}")


def upload_clip_with_thumbnail_and_notify(clip_path: str, session_id: str, video_id: int, event_id: int):
    """
    클립 + 썸네일 업로드 + 백엔드 절도 이벤트 종료 API 호출 (비동기)
    recording_service.py의 _save_task()에서 호출
    
    Args:
        clip_path: 클립 영상 파일 경로
        session_id: 세션 ID
        video_id: Video ID
        event_id: 이미 생성된 Event ID (recording_service.py에서 전달)
    """
    from app.services.backend_api import send_theft_event_end
    from app.core.utils import create_thumbnail_from_video
    from datetime import datetime
    
    try:
        # 1. 썸네일 생성
        thumbnail_path = clip_path.replace(".mp4", "_thumb.jpg")
        thumbnail_created = create_thumbnail_from_video(clip_path, thumbnail_path, frame_index=0)
        
        if not thumbnail_created:
            logger.warning(f"⚠️ [S3] 썸네일 생성 실패")
            return
        
        # 2. 썸네일 S3 업로드
        import uuid
        thumbnail_filename = os.path.basename(thumbnail_path)
        thumbnail_s3_key = f"thumbnail/{uuid.uuid4()}_{thumbnail_filename}"
        thumbnail_upload = upload_file_to_s3(thumbnail_path, thumbnail_s3_key, "image/jpeg")
        
        if not thumbnail_upload:
            logger.warning(f"⚠️ [S3] 썸네일 업로드 실패")
            return
        
        # 3. 클립 영상 S3 업로드
        clip_filename = os.path.basename(clip_path)
        clip_s3_key = f"clip/{uuid.uuid4()}_{clip_filename}"
        clip_upload = upload_file_to_s3(clip_path, clip_s3_key, "video/mp4")
        
        if not clip_upload:
            logger.warning(f"⚠️ [S3] 클립 업로드 실패")
            return
        
        logger.info(f"✅ [S3] 절도 클립 업로드 완료")
        
        # 4. 백엔드 API 호출 (절도 이벤트 종료) → clipUrl 포함
        # event_id는 recording_service.py에서 이미 생성되어 전달됨
        send_theft_event_end(
            event_id=event_id,
            clip_url=clip_upload,
            end_time=datetime.now().isoformat(),
            thumbnail_url=thumbnail_upload
        )
            
    except Exception as e:
        logger.error(f"❌ [S3] 클립 비동기 업로드 오류: {e}")


def upload_mismatch_session_and_notify(
    hall_video_path: str, hall_json_path: str, hall_video_id: Optional[int],
    kiosk_video_path: str, kiosk_json_path: str, kiosk_video_id: Optional[int],
    session_id: str,  # analysisSessionId
    store_session_id: str  # storeSessionId (Store 조회용)
):
    """
    Mismatch 발생 시: Hall/Kiosk 영상 업로드 + Video End + Mismatch End 알림
    """
    from app.services.backend_api import send_video_end, send_mismatch_event_end
    from app.core.utils import create_thumbnail_from_video
    import json
    
    try:
        # 1. Hall 영상 업로드
        hall_result = upload_full_session(hall_video_path, hall_json_path, session_id)
        hall_key = hall_result.get("video_key")
        
        # 1-1. Hall Video End 알림
        if hall_key and hall_video_id:
            with open(hall_json_path, 'r') as f:
                hall_meta = json.load(f)
                duration = int(hall_meta.get("duration", 0) * 1000)
            send_video_end(hall_video_id, hall_key, duration)
            
        # 2. Kiosk 영상 업로드
        kiosk_result = upload_full_session(kiosk_video_path, kiosk_json_path, session_id)
        kiosk_key = kiosk_result.get("video_key")
        
        # 2-1. Kiosk Video End 알림
        if kiosk_key and kiosk_video_id:
            with open(kiosk_json_path, 'r') as f:
                kiosk_meta = json.load(f)
                duration = int(kiosk_meta.get("duration", 0) * 1000)
            send_video_end(kiosk_video_id, kiosk_key, duration)
            
        # 3. Mismatch End 알림 (둘 다 성공 시)
        if hall_key and kiosk_key:
            # 썸네일 생성 (Kiosk 영상 기준)
            thumb_path = kiosk_video_path.replace(".mp4", "_thumb.jpg")
            if create_thumbnail_from_video(kiosk_video_path, thumb_path, frame_index=0):
                import uuid
                thumb_filename = os.path.basename(thumb_path)
                thumb_key = f"thumbnail/{uuid.uuid4()}_{thumb_filename}"
                upload_file_to_s3(thumb_path, thumb_key, "image/jpeg")
            else:
                thumb_key = None
            
            send_mismatch_event_end(
                session_id=store_session_id,  # storeSessionId로 Store 조회
                hall_clip_url=hall_key,
                kiosk_clip_url=kiosk_key,
                end_time=datetime.now().isoformat(),
                thumbnail_url=thumb_key
            )
            
    except Exception as e:
        logger.error(f"❌ [S3] Mismatch 세션 업로드/알림 실패: {e}")
