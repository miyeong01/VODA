# ==========================================
# 1단계: Build 단계 (Vite 빌드)
# ==========================================
FROM node:lts-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm install

# [핵심 수정] docker-compose에서 --build-arg로 넘겨준 값을 받습니다.
ARG VITE_API_TARGET
ARG VITE_API_URL
ARG VITE_WS_URL
ARG VITE_STORE_ID
ARG VITE_KIOSK_ID

# [핵심 수정] 받은 값을 환경변수로 설정해야 'npm run build' 때 Vite가 읽을 수 있습니다.
ENV VITE_API_TARGET=$VITE_API_TARGET
ENV VITE_API_URL=$VITE_API_URL
ENV VITE_WS_URL=$VITE_WS_URL
ENV VITE_STORE_ID=$VITE_STORE_ID
ENV VITE_KIOSK_ID=$VITE_KIOSK_ID

COPY . .
RUN CI=false npm run build

# ==========================================
# 2단계: Run 단계 (Nginx 서빙)
# ==========================================
FROM nginx:stable-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
# (주의) 프로젝트 내에 default.conf 파일이 있어야 합니다.
COPY ./default.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]