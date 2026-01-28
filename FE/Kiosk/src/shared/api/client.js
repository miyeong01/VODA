import axios from 'axios';

// BASE_URL 상수 (DRY 원칙)
// - 로컬 개발(npm run dev): "/api" → Vite 프록시가 /api 제거 → localhost:8080
// - Docker/배포: "/api" → Nginx 프록시가 /api 제거 → backend:8080
// 모든 환경에서 상대 경로만 사용 (프록시 방식)

const apiUrl = import.meta.env.VITE_API_URL || '/api';
const BASE_URL = apiUrl;

export const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});
