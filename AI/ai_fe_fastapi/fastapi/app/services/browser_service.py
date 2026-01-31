"""
Selenium 브라우저 관리 서비스

이 모듈은 Headless Chrome 브라우저를 관리하여
AI Viewer 페이지를 자동으로 실행합니다.
"""
import os
import logging
import urllib.parse
import asyncio
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from app.core.config import get_settings
from app.services.backend_api import get_connection_token

logger = logging.getLogger(__name__)

# 세션별 브라우저 인스턴스 저장소
_browser_instances: Dict[str, webdriver.Chrome] = {}

# 세션별 sessionId 저장소 (WebSocket에서 사용)
_session_ids: Dict[str, str] = {}


def get_chrome_options(headless: bool = True) -> Options:
    """
    Chrome 브라우저 옵션 설정
    
    - Headless 모드: GUI 없이 백그라운드 실행
    - Docker 호환 옵션 포함
    - 미디어 자동재생 허용
    """
    options = Options()

    if headless:
        options.add_argument("--headless=new")  # 최신 headless 모드

    # Docker 환경 필수 옵션
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # GPU 관련
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-software-rasterizer")

    # 미디어 자동재생 허용 (WebRTC 스트림)
    options.add_argument("--autoplay-policy=no-user-gesture-required")

    # 가짜 미디어 스트림 (테스트용)
    options.add_argument("--use-fake-ui-for-media-stream")
    options.add_argument("--use-fake-device-for-media-stream")

    # WebRTC 관련
    options.add_argument("--allow-running-insecure-content")
    options.add_argument("--disable-web-security")

    # 창 크기
    options.add_argument("--window-size=1280,720")

    # 로깅 최소화
    options.add_argument("--log-level=3")
    options.add_experimental_option('excludeSwitches', ['enable-logging'])

    return options


def find_chromedriver() -> str:
    """
    ChromeDriver 경로 찾기
    
    webdriver-manager가 설치한 chromedriver 경로를 직접 찾습니다.
    """
    from webdriver_manager.chrome import ChromeDriverManager
    from webdriver_manager.core.os_manager import ChromeType
    
    # ChromeDriverManager로 드라이버 경로 가져오기
    driver_path = ChromeDriverManager().install()
    
    # 경로가 THIRD_PARTY_NOTICES를 가리키면 수정
    if "THIRD_PARTY_NOTICES" in driver_path:
        # 상위 디렉토리에서 실제 chromedriver 찾기
        dir_path = os.path.dirname(driver_path)
        for file in os.listdir(dir_path):
            if file == "chromedriver" or file == "chromedriver.exe":
                driver_path = os.path.join(dir_path, file)
                break
                
    # 실행 권한 부여 (Mac/Linux)
    if os.path.exists(driver_path) and not driver_path.endswith(".exe"):
        os.chmod(driver_path, 0o755)
        
    logger.info(f"[Browser] ChromeDriver 경로: {driver_path}")
    return driver_path


async def start_browser(session_id: str, cameras: List[str] = None) -> dict:
    """
    Step 1: Selenium 브라우저 실행
    
    AI Viewer 페이지를 Headless 모드로 실행하여 
    OpenVidu 세션에 자동으로 접속합니다.
    
    Args:
        session_id: OpenVidu 세션 ID
        cameras: 카메라 역할 리스트 (Spring Boot에서 전달)
        
    Returns:
        실행 결과 딕셔너리
    """
    settings = get_settings()

    # 이미 실행 중인 브라우저가 있으면 종료
    if session_id in _browser_instances:
        logger.info(f"[Browser] 기존 브라우저 종료: {session_id}")
        stop_browser(session_id)

    try:
        # 1. Backend에서 토큰 발급
        logger.info(f"[Browser] Backend 토큰 발급 요청: {session_id}")
        token = get_connection_token(session_id, role="SUBSCRIBER")

        if not token:
            return {
                "success": False,
                "session_id": session_id,
                "message": "Failed to get OpenVidu token"
            }

        # 2. Chrome 옵션 설정
        options = get_chrome_options(headless=settings.CHROME_HEADLESS)

        # 3. ChromeDriver 경로 찾기 및 실행 (블로킹 방지)
        loop = asyncio.get_running_loop()
        driver_path = await loop.run_in_executor(None, find_chromedriver)
        
        service = Service(executable_path=driver_path)
        
        # 브라우저 실행도 무겁기 때문에 스레드로 분리
        driver = await loop.run_in_executor(None, lambda: webdriver.Chrome(service=service, options=options))

        # 4. AI Viewer URL 구성 (쿼리 파라미터로 세션 정보 전달)
        encoded_token = urllib.parse.quote(token, safe='')
        cameras_param = ",".join(cameras) if cameras else ""
        viewer_url = (
            f"{settings.AI_VIEWER_URL}"
            f"?sessionId={session_id}"
            f"&token={encoded_token}"
            f"&cameras={cameras_param}"
        )
        logger.info(f"[Browser] AI Viewer 접속: {settings.AI_VIEWER_URL}?sessionId={session_id}")

        # 5. 페이지 이동 (가장 중요: 여기서 블로킹되면 서버가 죽음)
        await loop.run_in_executor(None, lambda: driver.get(viewer_url))

        # 6. 브라우저 인스턴스 저장
        _browser_instances[session_id] = driver
        
        # 7. sessionId 저장 (WebSocket에서 사용)
        _session_ids[session_id] = session_id

        logger.info(f"[Browser] 브라우저 시작 완료: {session_id}")

        return {
            "success": True,
            "session_id": session_id,
            "message": "Browser started successfully",
            "viewer_url": viewer_url
        }

    except Exception as e:
        logger.error(f"[Browser] 브라우저 시작 실패: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "session_id": session_id,
            "message": str(e)
        }


def stop_browser(session_id: str) -> dict:
    """
    브라우저 종료

    Args:
        session_id: 종료할 세션 ID

    Returns:
        종료 결과 딕셔너리
    """
    if session_id not in _browser_instances:
        return {
            "success": False,
            "message": f"No browser found for session: {session_id}"
        }

    try:
        driver = _browser_instances.pop(session_id)
        driver.quit()
        logger.info(f"[Browser] 브라우저 종료 완료: {session_id}")

        return {
            "success": True,
            "session_id": session_id,
            "message": "Browser stopped successfully"
        }
    except Exception as e:
        logger.error(f"[Browser] 브라우저 종료 실패: {e}")
        return {
            "success": False,
            "message": str(e)
        }


def get_active_browsers() -> list:
    """활성 브라우저 목록 조회"""
    return list(_browser_instances.keys())


def get_current_session_id() -> Optional[str]:
    """현재 실행 중인 sessionId 반환 (WebSocket에서 사용)"""
    if _session_ids:
        # 가장 최근에 시작된 sessionId 반환
        return list(_session_ids.values())[-1]
    return None  # sessionId가 없으면 None 반환


def stop_all_browsers():
    """모든 브라우저 종료 (서버 종료 시)"""
    for session_id in list(_browser_instances.keys()):
        stop_browser(session_id)
    logger.info("[Browser] 모든 브라우저 종료 완료")
