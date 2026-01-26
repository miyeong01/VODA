"""
VODA AI RTC Server

OpenVidu 세션에 연결하여 실시간 영상 스트림을 수신하고
AI 분석 파이프라인으로 전달하는 서버입니다.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import rtc_router, openvidu_router, analysis_router, kiosk_router, video_router, debug_router
from app.core.config import settings
from app.services.frame_sampler import get_sampler

# 로깅 설정
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """서버 시작/종료 시 실행되는 코드"""
    # 시작 시
    print("\n")
    print("=" * 70)
    print("  VODA AI RTC Server 시작")
    print("=" * 70)
    print(f"  OpenVidu URL  : {settings.openvidu_url}")
    print(f"  Backend URL   : {settings.backend_url}")
    print(f"  프레임 샘플링 : {settings.sample_every_n_frames}프레임마다")
    print("=" * 70)
    print()
    print("📹 영상 수신 테스트 방법:")
    print("-" * 70)
    print("  1. FE에서 http://localhost:3000/dev/publisher 접속")
    print("  2. 세션 ID 확인 (기본값: store_105)")
    print("  3. '카메라 시작' → '송출 시작' 클릭")
    print("  4. 아래 명령으로 AI 서버에 연결 요청:")
    print()
    print('     curl -X POST http://localhost:8000/analysis/start \\')
    print('       -H "Content-Type: application/json" \\')
    print('       -d \'{"sessionId": "store_105", "cameras": ["KIOSK"]}\'')
    print()
    print("  5. 이 터미널에서 프레임 수신 로그 확인")
    print("-" * 70)
    print()

    # 프레임 샘플러 초기화
    sampler = get_sampler()
    logger.info(f"FrameSampler 초기화 완료: {sampler.get_stats()}")

    yield

    # 종료 시
    logger.info("VODA AI RTC Server 종료")


app = FastAPI(
    title="VODA AI RTC Server",
    description="OpenVidu 세션 영상 수신 및 AI 분석 서버",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://43.203.240.171:3000",
        "http://43.203.240.171:3001",
        "*"  # 개발 환경용 - 프로덕션에서는 제거
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(rtc_router.router, prefix="/rtc", tags=["WebRTC"])
app.include_router(openvidu_router.router, prefix="/openvidu", tags=["OpenVidu"])

# Spring 백엔드 호환 API (AiServerService에서 호출)
app.include_router(analysis_router.router, prefix="/analysis", tags=["Analysis"])
app.include_router(kiosk_router.router, prefix="/kiosk", tags=["Kiosk"])
app.include_router(video_router.router, prefix="/video", tags=["Video"])

# 디버그/테스트 API
app.include_router(debug_router.router, prefix="/debug", tags=["Debug"])


@app.get("/", tags=["Health"])
async def root():
    """헬스 체크 엔드포인트"""
    return {
        "status": "running",
        "service": "VODA AI RTC Server",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """상세 헬스 체크"""
    sampler = get_sampler()

    return {
        "status": "healthy",
        "config": {
            "openvidu_url": settings.openvidu_url,
            "backend_url": settings.backend_url,
            "sample_every_n_frames": settings.sample_every_n_frames,
            "target_frame_size": f"{settings.target_frame_width}x{settings.target_frame_height}"
        },
        "sampler": sampler.get_stats()
    }


# 로컬 실행
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
