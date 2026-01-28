import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd());
  const API_TARGET = env.VITE_API_TARGET || 'http://43.203.240.171:8080';
  const API_URL = env.VITE_API_URL || '/api'; // 기본값 /api

  return {
    plugins: [react()],
    define: {
      global: 'globalThis',
    },
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src'),
      },
      '/ws': {
        target: 'http://43.203.240.171:8080',
        ws: true,
        changeOrigin: true,
      },
    },
    server: {
      port: 3000,
      proxy: {
        // [API 프록시]
        [API_URL]: {
          target: API_TARGET,
          changeOrigin: true,
          // 핵심: 호출 경로에서 /api(또는 설정값)를 제거하고 백엔드에 전달
          rewrite: (path) => path.replaceAll(API_URL, '')
        },

        // [웹소켓 프록시]
        [env.VITE_WS_URL || '/ws']: {
          target: API_TARGET,
          ws: true,
          changeOrigin: true,
          // 웹소켓은 보통 경로를 그대로 쓰지만, 필요하다면 여기서도 rewrite 가능합니다.
        },
      },
    },
  };
});