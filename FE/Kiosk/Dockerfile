# ==========================================
# 1단계: Build 단계 (Vite 빌드)
# ==========================================
FROM node:lts-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm install

# 젠킨스에서 넘겨준 ARG 선언
ARG VITE_API_TARGET
ARG VITE_API_URL
ARG VITE_WS_URL
ARG VITE_STORE_ID
ARG VITE_KIOSK_ID
ARG VITE_KIOSK_SERIAL

# Vite 빌드 시점에 환경변수로 인식시키기 위해 ENV로 전환
ENV VITE_API_TARGET=$VITE_API_TARGET
ENV VITE_API_URL=$VITE_API_URL
ENV VITE_WS_URL=$VITE_WS_URL
ENV VITE_STORE_ID=$VITE_STORE_ID
ENV VITE_KIOSK_ID=$VITE_KIOSK_ID
ENV VITE_KIOSK_SERIAL=$VITE_KIOSK_SERIAL

COPY . .
RUN CI=false npm run build

# ==========================================
# 2단계: Run 단계 (Nginx 서빙)
# ==========================================
FROM nginx:stable-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY ./default.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]