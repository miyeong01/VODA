import axios from 'axios';

// Axios 인스턴스
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8080',
  headers: {
    'Content-Type': 'application/json',
  },
});

// 요청 인터셉터 (토큰 자동 주입)
api.interceptors.request.use(
  (config) => {
    // localStorage에서 auth-storage 가져오기
    const authStorage = localStorage.getItem('auth-storage');
    if (authStorage) {
      try {
        const { state } = JSON.parse(authStorage);
        const { accessToken } = state;

        if (accessToken) {
          // Authorization 헤더에 Bearer Token 추가
          config.headers.Authorization = `Bearer ${accessToken}`;
        }
      } catch (error) {
        console.error('토큰 파싱 에러:', error);
      }
    }
    return config;
  },
  (error) => Promise.reject(error)
);

export default api;