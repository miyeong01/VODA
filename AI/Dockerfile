# ==========================================
# Stage 1: Frontend Build (React)
# ==========================================
FROM node:18-alpine as builder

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

# 1. Timezone 설정 미리 적용 (멈춤 방지)
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 2. 시스템 패키지 설치
# [수정] openssh-server 추가
RUN apt-get update && \
    apt-get install -y -q --no-install-recommends \
    gnupg curl wget unzip libgl1-mesa-glx tzdata openssh-server && \
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list' && \
    apt-get update && \
    apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/*

# [신규] SSH 설정 (Root 로그인 허용)
# RunPod은 root 계정을 사용하므로 필수 설정입니다.
RUN mkdir -p /var/run/sshd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config

WORKDIR /app

# 3. Python 의존성 설치
COPY ai_fe_fastapi/fastapi/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. 소스 코드 복사
COPY ai_fe_fastapi/fastapi .
COPY ai_model_test /app/ai_model_test
COPY --from=builder /app/fe/build /app/app/static

# [신규] 시작 스크립트 복사 및 권한 부여
COPY start.sh /start.sh
RUN chmod +x /start.sh

# 5. 포트 노출 (SSH: 22, HTTP: 8000)
EXPOSE 8000 22

# [수정] 실행 명령어를 스크립트로 변경
CMD ["/start.sh"]