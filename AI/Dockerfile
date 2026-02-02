# ==========================================
# RunPod AI Docker 이미지 빌드 가이드
# ==========================================
# 
# 빌드 명령어:
# docker build -t your-dockerhub-username/voda-ai:latest -f Dockerfile .
# docker push your-dockerhub-username/voda-ai:latest
# 
# 환경 변수 (.env 파일):
# STORE_ID=1
# OPENVIDU_URL=https://ov.vodaa.shop
# OPENVIDU_SECRET=your_secret
# BACKEND_URL=https://vodaa.shop/api
# AWS_ACCESS_KEY_ID=your_key
# AWS_SECRET_ACCESS_KEY=your_secret
# AWS_S3_BUCKET=your_bucket
# ==========================================

# ==========================================
# Stage 1: Frontend Build (React)
# ==========================================
FROM node:18-alpine AS builder

WORKDIR /app/fe
COPY ai_fe_fastapi/fe/package*.json ./
RUN npm install

COPY ai_fe_fastapi/fe/ .

ARG VITE_WS_URL="ws://localhost:8000/ws/frame"
ENV VITE_WS_URL=$VITE_WS_URL
ARG VITE_API_URL="http://localhost:8000"
ENV VITE_API_URL=$VITE_API_URL

# [CRA] Static Resource 경로 수정 (FastAPI의 /static 마운트와 일치시키기 위함)
ENV PUBLIC_URL=/static

RUN npm run build

# ==========================================
# Stage 2: AI Backend Runtime
# ==========================================
FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime

# ⭐ 환경 변수 기본값 설정 (RunPod에서 오버라이드 가능)
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Seoul
ENV PROJECT_ROOT=/app

# ⭐ AI Service 환경 변수 (RunPod에서 주입)
ENV STORE_ID=1
ENV OPENVIDU_URL="https://ov.vodaa.shop"
ENV OPENVIDU_SECRET=""
ENV BACKEND_URL="http://vodaa.shop:8080/api"
ENV AI_VIEWER_URL="http://localhost:8000/static"
ENV CHROME_HEADLESS=True

# ⭐ AWS S3 환경 변수 (RunPod에서 주입)
ENV AWS_ACCESS_KEY_ID=""
ENV AWS_SECRET_ACCESS_KEY=""
ENV AWS_REGION="ap-northeast-2"
ENV AWS_S3_BUCKET=""

# ⭐ Product Detection 모델 경로 (PROJECT_ROOT 하위)
ENV PRODUCT_DETECTION_MODEL_PATH="/app/ai_model_test/models/checkpoints/item_detect_model.pt"
ENV PRODUCT_CLASS_INFO_YAML="/app/ai_model_test/models/checkpoints/class_info.yaml"
ENV PRODUCT_DETECTION_CONFIDENCE=0.5

# 1. Timezone 및 시스템 패키지 설치
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# ⭐ GPG 키 재설정 (캐시 문제 해결)
RUN rm -rf /var/lib/apt/lists/* && \
    apt-get clean && \
    mkdir -p /var/lib/apt/lists/partial

# ⭐ FFmpeg 및 필수 라이브러리 설치 (GPU 인코딩 지원)
RUN apt-get update && \
    apt-get install -y -q --no-install-recommends \
    gnupg curl wget unzip \
    libgl1-mesa-glx libglib2.0-0 \
    tzdata openssh-server \
    ffmpeg libx264-dev libavcodec-extra \
    libva-dev libva-drm2 va-driver-all \
    && rm -rf /var/lib/apt/lists/*

# ⭐ Google Chrome 설치 (Selenium용)
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list' && \
    apt-get update && \
    apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/*

# 2. SSH 설정 (RunPod 디버깅용)
RUN mkdir -p /var/run/sshd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config

WORKDIR /app

# 3. Python 의존성 설치
COPY ai_fe_fastapi/fastapi/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# [추가] MMCV 및 MMEngine 설치 (PyTorch 2.1.0, CUDA 11.8 호환 버전)
RUN pip install --no-cache-dir "numpy<2.0.0" mmengine && \
    pip install --no-cache-dir "mmcv>=2.0.0,<2.2.0" "numpy<2.0.0" -f https://download.openmmlab.com/mmcv/dist/cu118/torch2.1.0/index.html

# [추가] MMAction2 의존성 설치
RUN pip install --no-cache-dir "numpy<2.0.0" decord einops scipy matplotlib importlib-metadata

# ⭐ [추가] MMAction2 설치 (openmim 사용)
RUN pip install --no-cache-dir openmim && \
    mim install "mmaction2>=1.0.0"

# 4. 소스 코드 복사
COPY ai_fe_fastapi/fastapi /app
RUN rm -f /app/.env  # 이미지 내부의 .env 제거 (환경변수 사용)

# ⭐ AI 모델 및 설정 파일 복사 (PROJECT_ROOT 하위에 배치)
COPY ai_model_test /app/ai_model_test

# Frontend 빌드 결과 복사
COPY --from=builder /app/fe/build /app/static

# [검증] MMAction2 및 AI Service 임포트 테스트
RUN python -c "\
import sys; \
sys.path.append('/app'); \
print('✅ Step 1: MMAction2 임포트 테스트'); \
from mmaction.apis import init_recognizer; \
print('✅ Step 2: AI Service 임포트 테스트'); \
from app.services.ai_service import TheftDetectionService; \
print('✅ All imports successful!')"

# [검증] 모델 파일 존재 확인
RUN ls -lh /app/ai_model_test/models/checkpoints/*.pt && \
    ls -lh /app/ai_model_test/models/checkpoints/*.pth && \
    ls -lh /app/ai_model_test/models/checkpoints/*.yaml && \
    echo "✅ 모든 모델 파일 확인 완료"

# 6. start.sh 복사 및 실행 권한 부여
COPY start.sh /start.sh
RUN sed -i 's/\r$//' /start.sh && \
    chmod +x /start.sh

# 7. 포트 노출
EXPOSE 8000 22

# 8. 헬스체크 추가 (선택 사항)
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["/start.sh"]