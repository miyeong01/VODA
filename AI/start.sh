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

# [시니어의 팁]
# 1. 2>&1 : 표준 에러(stderr)까지 표준 출력(stdout)으로 통합합니다.
# 2. | tee /workspace/fastapi.log : 통합된 로그를 화면에 뿌리면서 파일로 저장합니다.
# /workspace 폴더는 Pod을 재시작해도 데이터가 남는 안전한 장소입니다.
exec uvicorn main:app --host 0.0.0.0 --port 8000 2>&1 | tee /workspace/fastapi.log