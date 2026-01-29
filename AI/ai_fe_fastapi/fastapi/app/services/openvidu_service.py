"""
OpenVidu 토큰 발급 서비스

FastAPI에서 직접 OpenVidu API를 호출하여 토큰을 발급받습니다.
"""
import logging
import httpx
import base64
from app.core.config import get_settings

logger = logging.getLogger(__name__)


async def get_openvidu_token(session_id: str, role: str = "SUBSCRIBER") -> str:
    """
    OpenVidu 서버에서 토큰 발급

    Args:
        session_id: OpenVidu 세션 ID
        role: 연결 역할 (SUBSCRIBER, PUBLISHER 등)

    Returns:
        OpenVidu 토큰 문자열
    """
    settings = get_settings()

    # OpenVidu API URL
    base_url = settings.OPENVIDU_URL.rstrip('/')

    # Basic Auth 헤더 생성
    credentials = f"OPENVIDUAPP:{settings.OPENVIDU_SECRET}"
    auth_header = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {auth_header}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(verify=False) as client:
        try:
            # 1. 세션 생성 시도 (이미 존재하면 무시)
            session_url = f"{base_url}/openvidu/api/sessions"
            session_data = {"customSessionId": session_id}

            logger.info(f"[OpenVidu] 세션 생성 시도: {session_id}")
            
            session_resp = await client.post(
                session_url,
                json=session_data,
                headers=headers,
                timeout=30.0
            )

            if session_resp.status_code == 200:
                logger.info(f"[OpenVidu] 새 세션 생성됨: {session_id}")
            elif session_resp.status_code == 409:
                logger.info(f"[OpenVidu] 기존 세션 사용: {session_id}")
            else:
                logger.warning(f"[OpenVidu] 세션 응답: {session_resp.status_code} - {session_resp.text}")

            # 2. 커넥션(토큰) 생성
            connection_url = f"{base_url}/openvidu/api/sessions/{session_id}/connection"
            connection_data = {
                "role": role,
                "data": '{"clientData":"AI_VIEWER"}'
            }

            logger.info(f"[OpenVidu] 토큰 발급 요청: {session_id}")
            conn_resp = await client.post(
                connection_url,
                json=connection_data,
                headers=headers,
                timeout=30.0
            )

            if conn_resp.status_code == 200:
                result = conn_resp.json()
                token = result.get("token", "")
                logger.info(f"[OpenVidu] 토큰 발급 성공: {token[:50]}...")
                return token
            else:
                logger.error(f"[OpenVidu] 토큰 발급 실패: {conn_resp.status_code} - {conn_resp.text}")
                return ""

        except Exception as e:
            logger.error(f"[OpenVidu] API 호출 오류: {e}")
            return ""


def get_openvidu_token_sync(session_id: str, role: str = "SUBSCRIBER") -> str:
    """
    동기 방식 토큰 발급 (Selenium 서비스에서 사용)
    """
    import asyncio

    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(get_openvidu_token(session_id, role))
