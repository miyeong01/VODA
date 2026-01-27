import axios from 'axios';

// VITE_API_TARGET (절대 경로) + VITE_API_URL (상대 경로) 조합
// Docker 환경: 둘 다 빈 문자열이면 상대 경로로 요청 (Nginx 프록시)
const apiTarget = import.meta.env.VITE_API_TARGET;
const apiUrl = import.meta.env.VITE_API_URL || '';
// const BASE_URL = apiTarget ? apiTarget + apiUrl : apiUrl;
const BASE_URL = apiTarget;

export const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});
