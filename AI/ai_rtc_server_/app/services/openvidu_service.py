import httpx
from app.core.config import settings


async def get_openvidu_token(session_id: str) -> str | None:
    """
    백엔드 API를 통해 OpenVidu 세션 토큰을 발급받습니다.

    Args:
        session_id: OpenVidu 세션 ID

    Returns:
        토큰 문자열 또는 None (실패 시)
    """
    async with httpx.AsyncClient(verify=False, timeout=30.0) as client:
        url = f"{settings.backend_url}/sessions/{session_id}/connections"

        try:
            response = await client.post(url)

            if response.status_code == 404:
                print(f"[OpenViduService] 세션을 찾을 수 없음: {session_id}")
                return None

            response.raise_for_status()

            result = response.json()

            # 백엔드 응답 형식: {"code": 200, "message": "...", "data": {"token": "..."}}
            if "data" in result and "token" in result["data"]:
                return result["data"]["token"]
            elif "token" in result:
                return result["token"]
            else:
                print(f"[OpenViduService] 예상치 못한 응답 형식: {result}")
                return None

        except httpx.HTTPStatusError as e:
            print(f"[OpenViduService] 백엔드 API 오류: {e.response.text}")
            return None
        except httpx.TimeoutException:
            print(f"[OpenViduService] 백엔드 API 타임아웃")
            return None
        except Exception as e:
            print(f"[OpenViduService] 예상치 못한 오류: {e}")
            return None
