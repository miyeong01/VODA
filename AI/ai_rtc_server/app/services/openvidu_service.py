import os
import httpx
from dotenv import load_dotenv

load_dotenv()

# 백엔드 API URL (우리 Spring Boot 서버)
BACKEND_URL = os.getenv("BACKEND_URL", "http://43.203.240.171:8080")

async def get_openvidu_token(session_id: str):
    """
    백엔드 API를 통해 OpenVidu 세션 토큰을 발급받습니다.
    """
    async with httpx.AsyncClient(verify=False) as client:
        # 백엔드 API 경로: POST /sessions/{sessionId}/connections
        url = f"{BACKEND_URL}/sessions/{session_id}/connections"

        try:
            response = await client.post(url)

            # 세션이 존재하지 않는 경우 등 에러 처리
            if response.status_code == 404:
                print(f"Error: Session {session_id} not found.")
                return None

            response.raise_for_status()

            # 백엔드 응답 형식: {"status": "...", "message": "...", "data": {"token": "..."}}
            result = response.json()

            # data 필드에서 token 추출
            if "data" in result and "token" in result["data"]:
                return result["data"]["token"]
            # 또는 직접 token 필드가 있을 수 있음
            elif "token" in result:
                return result["token"]
            else:
                print(f"Error: Unexpected response format: {result}")
                return None

        except httpx.HTTPStatusError as e:
            print(f"Backend API Error: {e.response.text}")
            return None
        except Exception as e:
            print(f"Unexpected Error: {e}")
            return None