import axios from 'axios';
import { useAuthStore } from '@/features/auth/model/useAuthStore';

// BASE_URL 상수 (DRY 원칙)
<<<<<<< HEAD
// VITE_API_TARGET (절대 경로) + VITE_API_URL (상대 경로) 조합
// Docker 환경: 둘 다 빈 문자열이면 상대 경로로 요청 (Nginx 프록시)
const apiTarget = import.meta.env.VITE_API_TARGET;
const apiUrl = import.meta.env.VITE_API_URL || '';
const BASE_URL = apiTarget ? apiTarget + apiUrl : apiUrl;
=======
// - 로컬 개발(npm run dev): "/api" → Vite 프록시가 /api 제거 → localhost:8080
// - Docker/배포: "/api" → Nginx 프록시가 /api 제거 → backend:8080
// 모든 환경에서 상대 경로만 사용 (프록시 방식)
const apiUrl = import.meta.env.VITE_API_URL || '/api';
const BASE_URL = apiUrl;
>>>>>>> 12c02282b2d4a8cde523cfada368a115943c8b7e

// Axios 인스턴스
const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 토큰 재발급 중복 방지 플래그
let isRefreshing = false;
// 토큰 재발급 대기 중인 요청들
let failedQueue = [];

// 대기 중인 요청들 처리
const processQueue = (error, token = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

// 요청 인터셉터 (토큰 자동 주입)
api.interceptors.request.use(
  (config) => {
    const { accessToken } = useAuthStore.getState();
    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 응답 인터셉터 (401 에러 시 토큰 재발급)
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // 401 에러이고, 재시도하지 않은 요청인 경우
    if (error.response?.status === 401 && !originalRequest._retry) {
      // 로그인, 회원가입, 토큰 재발급 요청은 제외
      if (
        originalRequest.url?.includes('/auth/login') ||
        originalRequest.url?.includes('/auth/signup') ||
        originalRequest.url?.includes('/auth/refresh')
      ) {
        return Promise.reject(error);
      }

      // 이미 토큰 재발급 중이면 대기열에 추가
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            originalRequest.headers.Authorization = `Bearer ${token}`;
            return api(originalRequest);
          })
          .catch((err) => Promise.reject(err));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const { accessToken, refreshToken, clearAuth, updateTokens } = useAuthStore.getState();

      if (!refreshToken) {
        // Refresh Token이 없으면 로그아웃
        clearAuth();
        window.location.href = '/login';
        return Promise.reject(error);
      }

      try {
        // 토큰 재발급 API 호출
        const response = await axios.post(
          `${BASE_URL}/auth/refresh`,
          { refreshToken },
          {
            headers: {
              'Content-Type': 'application/json',
              Authorization: `Bearer ${accessToken}`,
            },
          }
        );

        const { accessToken: newAccessToken, refreshToken: newRefreshToken } = response.data.data;

        // Store Action을 통해 새 토큰 저장
        updateTokens(newAccessToken, newRefreshToken);

        // 대기 중인 요청들 처리
        processQueue(null, newAccessToken);

        // 원래 요청 재시도
        originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
        return api(originalRequest);
      } catch (refreshError) {
        // 토큰 재발급 실패 시 Store Action을 통해 로그아웃
        processQueue(refreshError, null);
        clearAuth();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default api;