# ==========================================
# 1단계: Build 단계
# ==========================================
FROM node:lts-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm install

# 젠킨스 environment 블록에 정의된 모든 VITE_ 변수를 받습니다.
ARG VITE_API_TARGET
ARG VITE_API_URL
ARG VITE_WS_URL
ARG VITE_STORE_ID

ENV VITE_API_TARGET=$VITE_API_TARGET
ENV VITE_API_URL=$VITE_API_URL
ENV VITE_WS_URL=$VITE_WS_URL
ENV VITE_STORE_ID=$VITE_STORE_ID

COPY . .
RUN CI=false npm run build

# ==========================================
# 2단계: Run 단계
# ==========================================
FROM nginx:stable-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY ./default.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]