import boto3
import os
import logging
import threading
import asyncio
from typing import Optional, Dict
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import get_settings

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
    로컬 파일을 S3에 업로드 (0바이트 체크 포함)
    """
    settings = get_settings()
    client = init_s3_client()

    # 1. 파일 존재 여부 확인
    if not os.path.exists(file_path):
        logger.error(f"❌ [S3] 파일이 존재하지 않음: {file_path}")
        return None

    # 2. [중요] 0바이트 파일 업로드 방지
    try:
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            logger.error(f"❌ [S3] 파일 크기가 0바이트입니다. 업로드 중단: {file_path}")
            return None

        logger.info(f"☁️ [S3] 업로드 시작: {os.path.basename(file_path)} ({file_size / 1024 / 1024:.2f} MB)")

        client.upload_file(
            file_path,
            settings.AWS_S3_BUCKET,
            s3_key,
            ExtraArgs={'ContentType': content_type}
        )

        # S3 키 반환 (성공)
        return s3_key

    except (BotoCoreError, ClientError) as e:
        logger.error(f"❌ [S3] AWS 업로드 에러: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [S3] 예상치 못한 파일 오류: {e}")
        return None


def upload_full_session(video_path: str, json_path: str, session_id: str) -> Dict[str, Optional[str]]:
    """
    Full 세션 녹화 영상 + 메타데이터 JSON을 S3에 업로드
    ★ 수정: 재인코딩(ensure_h264_codec) 제거 -> Recorder가 만든 파일 신뢰
    """
    import uuid

    # S3 키 생성 (백엔드 규칙)
    video_filename = os.path.basename(video_path)
    json_filename = os.path.basename(json_path)

    video_s3_key = f"full/{uuid.uuid4()}_{video_filename}"
    json_s3_key = f"full/{uuid.uuid4()}_{json_filename}"

    logger.info(f"📦 [S3] Full 세션 업로드 진입 (session_id: {session_id})")

    # 영상 업로드 (변환 없이 바로 업로드)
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
        logger.warning(f"⚠️ [S3] Full 세션 업로드 일부 실패 (Video: {bool(video_result)}, JSON: {bool(json_result)})")

    return result


def upload_clip_with_thumbnail(clip_path: str, thumbnail_path: str) -> Dict[str, Optional[str]]:
    """
    절도 감지 클립 영상 + 썸네일 이미지를 S3에 업로드
    """
    import uuid

    clip_filename = os.path.basename(clip_path)
    thumbnail_filename = os.path.basename(thumbnail_path)

    clip_s3_key = f"clip/{uuid.uuid4()}_{clip_filename}"
    thumbnail_s3_key = f"thumbnail/{uuid.uuid4()}_{thumbnail_filename}"

    logger.info(f"🚨 [S3] 절도 클립 업로드 시작")

    clip_result = upload_file_to_s3(clip_path, clip_s3_key, "video/mp4")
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
    """
    from app.services.backend_api import send_video_end

    try:
        # S3 업로드
        result = upload_full_session(video_path, json_path, session_id)

        # 업로드 성공 시에만 백엔드 알림
        if result.get("video_key"):
            send_video_end(video_id, result["video_key"], duration)
            logger.info(f"📡 [API] 영상 종료 알림 전송 완료 (videoId: {video_id})")
        else:
            logger.warning(f"⚠️ [API] S3 업로드 실패로 영상 종료 알림 생략 (videoId: {video_id})")

    except Exception as e:
        logger.error(f"❌ [S3] Full 세션 비동기 처리 중 오류: {e}")
    finally:
        # (선택사항) 로컬 파일 정리
        # if os.path.exists(video_path): os.remove(video_path)
        pass


def upload_clip_with_thumbnail_and_notify(clip_path: str, session_id: str, video_id: int, event_id: int):
    """
    클립 + 썸네일 업로드 + 백엔드 절도 이벤트 종료 API 호출 (비동기)
    ★ 수정: 재인코딩 로직 제거
    """
    from app.services.backend_api import send_theft_event_end
    from app.core.utils import create_thumbnail_from_video
    from datetime import datetime
    import uuid

    try:
        # 1. 썸네일 생성
        thumbnail_path = clip_path.replace(".mp4", "_thumb.jpg")
        # 썸네일 생성 함수가 실패해도 클립은 올라가야 하므로 try-except 처리 가능
        thumbnail_created = create_thumbnail_from_video(clip_path, thumbnail_path, frame_index=0)

        if not thumbnail_created:
            logger.warning(f"⚠️ [S3] 썸네일 생성 실패 (파일이 없거나 손상됨)")
            return

        # 2. 썸네일 업로드
        thumbnail_filename = os.path.basename(thumbnail_path)
        thumbnail_s3_key = f"thumbnail/{uuid.uuid4()}_{thumbnail_filename}"
        thumbnail_upload = upload_file_to_s3(thumbnail_path, thumbnail_s3_key, "image/jpeg")

        # 3. 클립 영상 업로드 (변환 없이 원본 사용)
        clip_filename = os.path.basename(clip_path)
        clip_s3_key = f"clip/{uuid.uuid4()}_{clip_filename}"
        clip_upload = upload_file_to_s3(clip_path, clip_s3_key, "video/mp4")

        # 4. 둘 다 성공 시 백엔드 알림
        if clip_upload and thumbnail_upload:
            send_theft_event_end(
                event_id=event_id,
                clip_url=clip_upload,
                end_time=datetime.now().isoformat(),
                thumbnail_url=thumbnail_upload
            )
            logger.info(f"📡 [API] 절도 이벤트 종료 알림 전송 완료 (eventId: {event_id})")
        else:
            logger.warning(f"⚠️ [API] S3 업로드 실패로 절도 종료 알림 생략")

    except Exception as e:
        logger.error(f"❌ [S3] 클립 비동기 처리 중 오류: {e}")


def upload_mismatch_session_and_notify(
    hall_video_path: str, hall_json_path: str, hall_video_id: Optional[int],
    kiosk_video_path: str, kiosk_json_path: str, kiosk_video_id: Optional[int],
    session_id: str,
    store_session_id: str
):
    """
    Mismatch 발생 시: Hall/Kiosk 영상 업로드 + Video End + Mismatch End 알림
    """
    from app.services.backend_api import send_video_end, send_mismatch_event_end
    from app.core.utils import create_thumbnail_from_video
    import json
    import uuid
    from datetime import datetime

    try:
        # 1. Hall 영상 처리
        hall_result = upload_full_session(hall_video_path, hall_json_path, session_id)
        hall_key = hall_result.get("video_key")

        if hall_key and hall_video_id:
            duration = 0
            if os.path.exists(hall_json_path):
                with open(hall_json_path, 'r') as f:
                    hall_meta = json.load(f)
                    duration = int(hall_meta.get("duration", 0) * 1000)
            send_video_end(hall_video_id, hall_key, duration)

        # 2. Kiosk 영상 처리
        kiosk_result = upload_full_session(kiosk_video_path, kiosk_json_path, session_id)
        kiosk_key = kiosk_result.get("video_key")

        if kiosk_key and kiosk_video_id:
            duration = 0
            if os.path.exists(kiosk_json_path):
                with open(kiosk_json_path, 'r') as f:
                    kiosk_meta = json.load(f)
                    duration = int(kiosk_meta.get("duration", 0) * 1000)
            send_video_end(kiosk_video_id, kiosk_key, duration)

        # 3. Mismatch 알림
        if hall_key and kiosk_key:
            # 썸네일 (Kiosk 기준)
            thumb_path = kiosk_video_path.replace(".mp4", "_thumb.jpg")
            thumb_key = None
            if create_thumbnail_from_video(kiosk_video_path, thumb_path, frame_index=0):
                thumb_filename = os.path.basename(thumb_path)
                thumb_key = f"thumbnail/{uuid.uuid4()}_{thumb_filename}"
                thumb_key = upload_file_to_s3(thumb_path, thumb_key, "image/jpeg")

            send_mismatch_event_end(
                session_id=store_session_id,
                hall_clip_url=hall_key,
                kiosk_clip_url=kiosk_key,
                end_time=datetime.now().isoformat(),
                thumbnail_url=thumb_key
            )

    except Exception as e:
        logger.error(f"❌ [S3] Mismatch 세션 처리 중 오류: {e}")