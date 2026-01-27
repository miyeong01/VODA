# RunPod/Docker용 Dockerfile
# Chrome Headless + FastAPI + AI Viewer

FROM python:3.10-slim

# 환경 변수 설정
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# 시스템 패키지 설치 (Chrome + dependencies)
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    gnupg \
    curl \
    unzip \
    xvfb \
    libxi6 \
    libgconf-2-4 \
    libnss3 \
    libxss1 \
    libasound2 \
    libatk-bridge2.0-0 \
    libgtk-3-0 \
    libdrm2 \
    libgbm1 \
    fonts-liberation \
    libappindicator3-1 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Chrome 설치
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

# Node.js 설치 (React 빌드용)
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# 작업 디렉토리 설정
WORKDIR /app

# Python 의존성 설치
COPY fastapi/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# React AI Viewer 빌드
COPY fe/ ./fe/
WORKDIR /app/fe
RUN npm install && npm run build

# FastAPI 코드 복사
WORKDIR /app
COPY fastapi/ ./

# React 빌드 결과물을 static으로 서빙하기 위해 복사
RUN mkdir -p /app/static
RUN cp -r /app/fe/build/* /app/static/

# 환경 변수 (런타임에 오버라이드 가능)
ENV HOST=0.0.0.0
ENV PORT=8000
ENV CHROME_HEADLESS=true
ENV AI_VIEWER_URL=http://localhost:8000/static/index.html

# 포트 노출
EXPOSE 8000

# Xvfb와 함께 서버 실행 (가상 디스플레이)
CMD ["sh", "-c", "Xvfb :99 -screen 0 1280x720x24 & export DISPLAY=:99 && uvicorn main:app --host 0.0.0.0 --port 8000"]
