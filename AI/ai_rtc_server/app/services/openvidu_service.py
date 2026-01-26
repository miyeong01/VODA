import httpx
from app.core.config import settings


async def get_openvidu_token(session_id: str, camera_role: str = "AI_ANALYZER") -> str | None:
    """
    백엔드 API를 통해 OpenVidu 세션 토큰을 발급받습니다.

    Args:
        session_id: OpenVidu 세션 ID
        camera_role: 카메라 역할 (KIOSK, MAIN_HALL, AI_ANALYZER 등)

    Returns:
        토큰 문자열 또는 None (실패 시)
    """
    async with httpx.AsyncClient(verify=False, timeout=30.0) as client:
        url = f"{settings.backend_url}/sessions/{session_id}/connections"

        # 백엔드 API 요청 본문: {"role": "AI_ANALYZER"}
        request_body = {"role": camera_role}

        try:
            print(f"[OpenViduService] 토큰 요청: {url}")
            print(f"[OpenViduService] 요청 본문: {request_body}")

            response = await client.post(
                url,
                json=request_body,
                headers={"Content-Type": "application/json"}
            )

            print(f"[OpenViduService] 응답 상태: {response.status_code}")

            if response.status_code == 404:
                print(f"[OpenViduService] 세션을 찾을 수 없음: {session_id}")
                print(f"[OpenViduService] 응답 내용: {response.text[:500]}")
                return None

            response.raise_for_status()

            result = response.json()
            print(f"[OpenViduService] 응답 JSON: {result}")

            # 백엔드 응답 형식: {"code": 200, "message": "...", "data": {"token": "..."}}
            if "data" in result and "token" in result["data"]:
                token = result["data"]["token"]
                print(f"[OpenViduService] 토큰 발급 성공")
                return token
            elif "token" in result:
                return result["token"]
            else:
                print(f"[OpenViduService] 예상치 못한 응답 형식: {result}")
                return None

        except httpx.HTTPStatusError as e:
            print(f"[OpenViduService] 백엔드 API 오류: {e.response.status_code}")
            print(f"[OpenViduService] 오류 내용: {e.response.text[:500]}")
            return None
        except httpx.TimeoutException:
            print(f"[OpenViduService] 백엔드 API 타임아웃")
            return None
        except Exception as e:
            print(f"[OpenViduService] 예상치 못한 오류: {e}")
            import traceback
            traceback.print_exc()
            return None
