import os
from pydantic_settings import BaseSettings
from pydantic import Field
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """AI RTC Server 설정"""

    # OpenVidu 설정
    openvidu_url: str = Field(
        default="https://www.voidaa.shop",
        description="OpenVidu 서버 URL"
    )
    openvidu_secret: str = Field(
        default="",
        description="OpenVidu 서버 시크릿"
    )

    # 백엔드 API 설정
    backend_url: str = Field(
        default="http://43.203.240.171:8080",
        description="Spring Boot 백엔드 URL"
    )

    # 프레임 샘플링 설정
    sample_every_n_frames: int = Field(
        default=30,
        description="N프레임마다 1개 샘플링 (30fps 기준 1fps)"
    )
    target_frame_width: int = Field(
        default=640,
        description="AI 분석용 프레임 너비"
    )
    target_frame_height: int = Field(
        default=480,
        description="AI 분석용 프레임 높이"
    )

    # AI 모델 설정 (AI 담당자용)
    model_path: str = Field(
        default="models/yolo.pt",
        description="YOLO 모델 경로"
    )
    detection_confidence_threshold: float = Field(
        default=0.5,
        description="탐지 신뢰도 임계값"
    )

    # 서버 설정
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    debug: bool = Field(default=True)

    # 알림 설정
    alert_cooldown_seconds: int = Field(
        default=10,
        description="동일 세션 알림 쿨다운 (초)"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
