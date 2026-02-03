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
ENV AI_VIEWER_URL="http://localhost:8000/static"

# 1. Timezone 및 시스템 패키지 설치
# [수정] libglib2.0-0 추가 (OpenCV 에러 방지용 필수 패키지)
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone
RUN apt-get update && \
    apt-get install -y -q --no-install-recommends \
    gnupg curl wget unzip libgl1-mesa-glx libglib2.0-0 tzdata openssh-server \
    libx264-dev libavcodec-extra && \
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list' && \
    apt-get update && \
    apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/*

# [추가] NVENC 지원 FFmpeg 정적 바이너리 설치
# conda 패키지 충돌 문제를 회피하고 NVENC 지원을 보장
RUN wget -q https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz && \
    tar -xf ffmpeg-release-amd64-static.tar.xz && \
    mv ffmpeg-*-amd64-static/ffmpeg /usr/local/bin/ffmpeg && \
    mv ffmpeg-*-amd64-static/ffprobe /usr/local/bin/ffprobe && \
    rm -rf ffmpeg-* && \
    chmod +x /usr/local/bin/ffmpeg /usr/local/bin/ffprobe && \
    # 기존 conda FFmpeg 제거 (구버전이므로 삭제)
    conda remove -y --force ffmpeg || true

# [중요] PATH 환경 변수 설정: /usr/local/bin을 먼저 검색하도록
ENV PATH="/usr/local/bin:$PATH"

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

# [검증] FFmpeg NVENC 지원 확인 (GPU 인코딩 가능 여부 체크)
RUN ffmpeg -encoders 2>&1 | grep -q h264_nvenc && echo "✅ FFmpeg NVENC 지원 확인됨" || echo "⚠️ NVENC 미지원 - CPU 인코딩만 사용 가능"

# 5. start.sh 복사 및 윈도우 줄바꿈 제거
COPY start.sh /start.sh
RUN sed -i 's/\r$//' /start.sh && \
    chmod +x /start.sh

EXPOSE 8000 22

CMD ["/start.sh"]