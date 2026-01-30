import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './app';
import './index.css';

// OpenVidu 타이밍 이슈 에러 필터링
const originalError = console.error;
console.error = (...args) => {
  const errorMessage = args[0]?.toString() || '';

  // OpenVidu participantLeft/Evicted 타이밍 이슈 무시
  if (
    errorMessage.includes('participantLeft') ||
    errorMessage.includes('participantEvicted') ||
    errorMessage.includes('unknown when') ||
    errorMessage.includes('Existing remote connections: {}') ||
    (errorMessage.includes('TypeError') && args[0]?.stack?.includes('onParticipantEvicted'))
  ) {
    console.warn('[OpenVidu 타이밍 이슈 - 무시됨]:', errorMessage);
    return;
  }

  originalError.apply(console, args);
};

// QueryClient 인스턴스 생성
const queryClient = new QueryClient();

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />

      {/* 개발 도구 */}
      <ReactQueryDevtools initialIsOpen={false}/>
    </QueryClientProvider>
  </StrictMode>,
);
