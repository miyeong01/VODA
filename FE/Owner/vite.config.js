import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig(({ mode }) => {
  // 1. 현재 작업 디렉토리의 .env 파일들을 로드합니다.
  const env = loadEnv(mode, process.cwd());

  // 2. 환경 변수에서 타겟 주소를 가져오고, 없으면 기존 도메인을 기본값으로 사용합니다.
  const API_TARGET = env.VITE_API_TARGET || 'https://vodaa.shop:8080';
  const API_URL = env.VITE_API_URL || '/api';

  return {
    plugins: [react()],
    
    // [중요] SockJS, StompJS 등에서 global 객체 참조 에러 방지
    define: {
      global: 'globalThis',
    },

    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src'),
      },
    },

    server: {
      port: 3001, // 점주 페이지용 포트 유지
      proxy: {
        // [API 프록시] /api 요청을 처리하고 접두사를 제거함
        [API_URL]: {
          target: API_TARGET,
          changeOrigin: true,
          rewrite: (path) => path.replace(new RegExp(`^${API_URL}`), ''),
        },

        // [웹소켓 프록시] /ws 요청 및 OpenVidu 통신 처리
        [env.VITE_WS_URL || '/ws']: {
          target: API_TARGET,
          ws: true, // 웹소켓 프록시 활성화
          changeOrigin: true,
        },
      },
    },
  };
});