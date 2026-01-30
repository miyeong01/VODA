import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# [변경] 모듈 임포트 경로 수정
from app.api import analysis_router, websocket_router, kiosk_router
from app.services.browser_service import stop_all_browsers, get_active_browsers
from app.core.config import get_settings

# [신규] 리팩토링된 서비스 모듈 임포트
from app.services.session_manager import session_manager
from app.services.inference_pipline import initialize_ai_model
from app.services.s3_service import init_s3_client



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
    """
    # 1. Startup
    settings = get_settings()
    logger.info("=" * 50)
    logger.info("AI Frame Analysis Server Starting...")
    logger.info(f"AI Viewer URL: {settings.AI_VIEWER_URL}")
    logger.info(f"OpenVidu URL: {settings.OPENVIDU_URL}")
    logger.info(f"Backend URL: {settings.BACKEND_URL}")
    logger.info("=" * 50)

    # [변경] AI 모델 초기화 (경로 검증 로직은 initialize_ai_model 내부로 이동됨)
    logger.info("[System] AI 모델 초기화 시도...")
    initialize_ai_model()
    
    # [NEW] 상품 인식 모델 초기화
    logger.info("[System] 상품 인식 모델 초기화 시도...")
    from app.services.product_detection_service import initialize_product_detection_model
    initialize_product_detection_model()
    
    # S3 클라이언트 초기화
    logger.info("[System] S3 클라이언트 초기화 시도...")
    init_s3_client()
    
    yield

    # 2. Shutdown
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
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(analysis_router.router)
app.include_router(websocket_router.router)
app.include_router(kiosk_router.router)

# Static 파일 서빙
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
    # [변경] session_manager를 통해 상태 조회
    return {
        "status": "healthy",
        "activeBrowsers": len(get_active_browsers()),
        "activeWebsockets": session_manager.get_active_count(),
        "sessions": session_manager.get_all_session_stats()  # 상세 세션 정보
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