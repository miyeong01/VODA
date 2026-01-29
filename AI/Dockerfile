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

# [핵심 수정 1] ENV로 설정하여 빌드 전체에 적용
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Seoul

# [핵심 수정 2] apt-get 실행 전, timezone 설정 파일을 강제로 미리 생성
# 이렇게 하면 설치 과정에서 물어보지 않고 넘어갑니다.
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# [핵심 수정 3] 패키지 설치 명령어 분리 및 구체화
# 1. 패키지 목록 업데이트
# 2. 필수 유틸리티 및 tzdata 설치 (설정 파일이 있어 안 물어봄)
# 3. Chrome 저장소 추가 및 설치
RUN apt-get update && \
    apt-get install -y -q --no-install-recommends \
    gnupg curl wget unzip libgl1-mesa-glx tzdata && \
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list' && \
    apt-get update && \
    apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 2. Python 의존성 설치
COPY ai_fe_fastapi/fastapi/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. 소스 코드 복사
COPY ai_fe_fastapi/fastapi .
COPY ai_model_test /app/ai_model_test

# 4. React 빌드 결과물 복사
COPY --from=builder /app/fe/build /app/app/static

# 5. 실행
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]