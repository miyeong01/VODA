import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';
import { App } from './app/index.jsx';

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

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>
);
