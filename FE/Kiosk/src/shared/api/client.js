import axios from 'axios';

<<<<<<< HEAD
// VITE_API_TARGET (절대 경로) + VITE_API_URL (상대 경로) 조합
// Docker 환경: 둘 다 빈 문자열이면 상대 경로로 요청 (Nginx 프록시)
const apiTarget = import.meta.env.VITE_API_TARGET;
const apiUrl = import.meta.env.VITE_API_URL || '';
const BASE_URL = apiTarget ? apiTarget + apiUrl : apiUrl;
=======
// BASE_URL 상수 (DRY 원칙)
// - 로컬 개발(npm run dev): "/api" → Vite 프록시가 /api 제거 → localhost:8080
// - Docker/배포: "/api" → Nginx 프록시가 /api 제거 → backend:8080
// 모든 환경에서 상대 경로만 사용 (프록시 방식)
const apiUrl = import.meta.env.VITE_API_URL || '/api';
const BASE_URL = apiUrl;
>>>>>>> 12c02282b2d4a8cde523cfada368a115943c8b7e

export const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});
