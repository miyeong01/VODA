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
ARG VITE_API_URL="http://localhost:8000"
ENV VITE_API_URL=$VITE_API_URL

# [CRA] Static Resource 경로 수정 (FastAPI의 /static 마운트와 일치시키기 위함)
ENV PUBLIC_URL=/static

RUN npm run build

# ==========================================
# Stage 2: AI Backend Runtime
# ==========================================
FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Seoul
ENV PROJECT_ROOT=/app

# ⭐ AWS S3 환경 변수 (RunPod에서 주입)
ENV AWS_ACCESS_KEY_ID=""
ENV AWS_SECRET_ACCESS_KEY=""
ENV AWS_REGION="ap-northeast-2"
ENV AWS_S3_BUCKET=""

# ⭐ Product Detection 모델 경로 (절대 경로로 설정)
ENV PRODUCT_DETECTION_MODEL_PATH="/app/ai_model_test/models/checkpoints/item_detect_model.pt"
ENV PRODUCT_CLASS_INFO_YAML="/app/ai_model_test/models/checkpoints/class_info.yaml"
ENV PRODUCT_DETECTION_CONFIDENCE=0.5
ENV AI_VIEWER_URL="http://localhost:8000/static"

# 1. Timezone 설정
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 2. 기본 패키지 설치 (디스크 공간 최적화를 위해 단계별 캐시 정리)
RUN apt-get update && \
    apt-get install -y -q --no-install-recommends \
    gnupg curl wget unzip ca-certificates && \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

# 3. 추가 패키지 설치 (libgl, openssh 등)
RUN apt-get update && \
    apt-get install -y -q --no-install-recommends \
    libgl1-mesa-glx libglib2.0-0 tzdata openssh-server && \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

# 4. Google Chrome 설치
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list && \
    apt-get update && \
    apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

# 5. FFmpeg 설치 (libx264 포함)
RUN conda remove -y ffmpeg --force || true && \
    rm -f /opt/conda/bin/ffmpeg /opt/conda/bin/ffprobe || true && \
    apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg && \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* && \
    echo "=== FFmpeg 설치 검증 ===" && \
    which ffmpeg && \
    ffmpeg -version | head -3 && \
    ffmpeg -codecs 2>/dev/null | grep -E "libx264|h264" | head -5


# 2. SSH 설정
RUN mkdir -p /var/run/sshd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config

WORKDIR /app

# 3. Python 의존성 설치
COPY ai_fe_fastapi/fastapi/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# [추가] MMCV 및 MMEngine 설치 (PyTorch 2.1.0, CUDA 11.8 호환 버전)
# NumPy 2.x 호환성 문제 해결: 모든 단계에서 numpy<2.0.0 유지
RUN pip install --no-cache-dir "numpy<2.0.0" mmengine && \
    pip install --no-cache-dir "mmcv>=2.0.0,<2.2.0" "numpy<2.0.0" -f https://download.openmmlab.com/mmcv/dist/cu118/torch2.1.0/index.html

# [추가] MMAction2 의존성 설치 (decord, einops, scipy, matplotlib, importlib-metadata)
RUN pip install --no-cache-dir "numpy<2.0.0" decord einops scipy matplotlib importlib-metadata

# 4. 소스 코드 복사 (루트에 풀기)
COPY ai_fe_fastapi/fastapi /app
RUN rm -f /app/.env  # [Conflict 방지] 이미지 내부의 .env 제거 -> 무조건 환경변수 사용

# AI 모델 및 정적 파일 복사
COPY ai_model_test /app/ai_model_test
COPY --from=builder /app/fe/build /app/static

# [검증] 빌드 시점에 AI Service 임포트 테스트 (실패 시 빌드 중단됨)
RUN python -c "import sys; sys.path.append('/app'); from app.services.ai_service import TheftDetectionService; print('✅ AI Service Import Success')"

# 5. start.sh 복사 및 윈도우 줄바꿈 제거
COPY start.sh /start.sh
RUN sed -i 's/\r$//' /start.sh && \
    chmod +x /start.sh

EXPOSE 8000 22

CMD ["/start.sh"]