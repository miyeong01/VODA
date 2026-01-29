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

RUN npm run build

# ==========================================
# Stage 2: AI Backend Runtime
# ==========================================
FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Seoul

# 1. Timezone 및 시스템 패키지 설치
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone
RUN apt-get update && \
    apt-get install -y -q --no-install-recommends \
    gnupg curl wget unzip libgl1-mesa-glx tzdata openssh-server && \
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list' && \
    apt-get update && \
    apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/*

# 2. SSH 설정
RUN mkdir -p /var/run/sshd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config

WORKDIR /app

# 3. Python 의존성 설치
COPY ai_fe_fastapi/fastapi/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. 소스 코드 복사 (경로 수정됨!)
# [기존] COPY ai_fe_fastapi/fastapi .
# [수정] 소스를 /app/app 폴더 안으로 넣습니다. 그래야 'app.main' import가 가능합니다.
COPY ai_fe_fastapi/fastapi /app/app

# AI 모델 및 정적 파일 복사
COPY ai_model_test /app/ai_model_test
COPY --from=builder /app/fe/build /app/app/static

# 5. start.sh 복사 및 윈도우 줄바꿈 제거
COPY start.sh /start.sh
RUN sed -i 's/\r$//' /start.sh && \
    chmod +x /start.sh

EXPOSE 8000 22

CMD ["/start.sh"]