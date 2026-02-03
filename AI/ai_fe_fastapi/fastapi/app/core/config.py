"""
환경 변수 관리 모듈
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """서버 설정"""
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Store ID (For Production Auto-Connect)
    STORE_ID: int = 1

    # AI Viewer Frontend URL
    AI_VIEWER_URL: str = "http://localhost:3002/ai-viewer"

    # OpenVidu
    OPENVIDU_URL: str = "https://ov.vodaa.shop"
    OPENVIDU_SECRET: str = ""

    # Backend
    BACKEND_URL: str = "http://vodaa.shop:8080/api"

    # Chrome
    CHROME_HEADLESS: bool = True

    # AWS S3
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "ap-northeast-2"
    AWS_S3_BUCKET: str = ""

    # Product Detection AI Model (환경별 자동 경로 설정)
    PRODUCT_DETECTION_MODEL_PATH: str = ""
    PRODUCT_CLASS_INFO_YAML: str = ""
    PRODUCT_DETECTION_CONFIDENCE: float = 0.5
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # 모델 경로가 환경 변수로 설정되지 않았다면 자동 감지
        if not self.PRODUCT_DETECTION_MODEL_PATH:
            import os
            env_root = os.getenv("PROJECT_ROOT")
            
            if env_root:
                # Docker 환경
                base_path = "/app/ai_model_test"
            else:
                # 로컬 환경
                base_path = "../../ai_model_test"
            
            self.PRODUCT_DETECTION_MODEL_PATH = f"{base_path}/models/checkpoints/item_detect_model.pt"
            self.PRODUCT_CLASS_INFO_YAML = f"{base_path}/models/checkpoints/class_info.yaml"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
