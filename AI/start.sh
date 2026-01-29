#!/bin/bash

# -------------------------------------------------------
# 1. RunPod 환경변수(PUBLIC_KEY)로 SSH 키 자동 등록
# -------------------------------------------------------
if [ "$PUBLIC_KEY" ]; then
    mkdir -p /root/.ssh
    chmod 700 /root/.ssh
    echo "$PUBLIC_KEY" >> /root/.ssh/authorized_keys
    chmod 600 /root/.ssh/authorized_keys
    echo "✅ SSH Key registered successfully from RunPod Env"
else
    echo "⚠️ No PUBLIC_KEY found in env. SSH login might fail."
fi

# -------------------------------------------------------
# 2. SSH 데몬 실행
# -------------------------------------------------------
service ssh start
echo "✅ SSH Service started"

# -------------------------------------------------------
# 3. FastAPI 서버 실행 (메인 프로세스)
# -------------------------------------------------------
echo "🚀 Starting FastAPI Server..."
# exec를 사용해야 프로세스 신호를 제대로 받습니다.
exec uvicorn app.main:app --host 0.0.0.0 --port 8000