import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 3001, 
    proxy: {
      '/api': {
        target: 'http://43.203.240.171:8080',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
      '/ws': {
        target: 'http://43.203.240.171:8080',
        ws: true,
        changeOrigin: true,
      },
    },
  },
  define: {
    global: 'window',
  },
});