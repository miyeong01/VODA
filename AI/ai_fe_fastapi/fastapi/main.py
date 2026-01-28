"""
AI Frame Analysis FastAPI Server

OpenVidu 세션의 영상 프레임을 수신하고 분석하는 서버입니다.

실행 방법:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000

테스트:
    1. POST /analysis/start로 분석 시작
    2. WebSocket ws://localhost:8000/ws/frame 로 프레임 수신
    3. GET /analysis/status로 상태 확인
"""
import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api import analysis_router, websocket_router
from app.services.browser_service import stop_all_browsers
from app.core.config import get_settings

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    애플리케이션 라이프사이클 관리

    - startup: 서버 시작 시 초기화
    - shutdown: 서버 종료 시 정리
    """
    # Startup
    settings = get_settings()
    logger.info("=" * 50)
    logger.info("AI Frame Analysis Server Starting...")
    logger.info(f"AI Viewer URL: {settings.AI_VIEWER_URL}")
    logger.info(f"OpenVidu URL: {settings.OPENVIDU_URL}")
    logger.info(f"Backend URL: {settings.BACKEND_URL}")
    logger.info("=" * 50)

    # AI 모델 경로 검증
    from app.api.websocket_router import YOLO_PATH, TSM_CONFIG, TSM_CHECKPOINT
    model_files = {
        "YOLO": YOLO_PATH,
        "TSM Config": TSM_CONFIG,
        "TSM Checkpoint": TSM_CHECKPOINT,
    }
    logger.info("[AI Model] 경로 검증:")
    all_exist = True
    for name, path in model_files.items():
        exists = os.path.exists(path)
        status = "OK" if exists else "NOT FOUND"
        logger.info(f"  {name}: {path} [{status}]")
        if not exists:
            all_exist = False
    if all_exist:
        logger.info("[AI Model] 모든 모델 파일 확인 완료 (첫 WebSocket 연결 시 로딩)")
    else:
        logger.warning("[AI Model] 일부 모델 파일이 없습니다. AI 추론이 실패할 수 있습니다.")

    yield

    # Shutdown
    logger.info("Server shutting down...")
    stop_all_browsers()
    logger.info("All browsers stopped. Goodbye!")


# FastAPI 앱 생성
app = FastAPI(
    title="VODA AI Frame Analysis Server",
    description="OpenVidu 세션의 영상 프레임을 수신하고 분석하는 서버",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발 중에는 모든 origin 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(analysis_router.router)
app.include_router(websocket_router.router)

# Static 파일 서빙 (Docker/RunPod 환경에서 React 빌드 결과물 서빙)
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir, html=True), name="static")
    logger.info(f"Static files mounted from: {static_dir}")


@app.get("/")
async def root():
    """헬스 체크 및 API 정보"""
    return {
        "service": "VODA AI Frame Analysis Server",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "start_analysis": "POST /analysis/start",
            "stop_analysis": "POST /analysis/stop",
            "get_status": "GET /analysis/status",
            "websocket_frame": "WS /ws/frame",
            "websocket_status": "WS /ws/status"
        }
    }


@app.get("/health")
async def health_check():
    """헬스 체크 엔드포인트"""
    from app.api.websocket_router import get_active_connections_count
    from app.services.browser_service import get_active_browsers
    from app.services.frame_processor import get_buffer_stats

    return {
        "status": "healthy",
        "activeBrowsers": len(get_active_browsers()),
        "activeWebsockets": get_active_connections_count(),
        "bufferStats": get_buffer_stats()
    }


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
