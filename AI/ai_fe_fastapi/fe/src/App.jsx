import React from 'react';
import AiViewerPage from './pages/AiViewerPage';

/**
 * AI Viewer 앱 엔트리 포인트
 *
 * URL 파라미터로 세션 정보를 받아 AiViewerPage를 렌더링합니다.
 *
 * 예시 URL:
 * http://localhost:3002/ai-viewer?sessionId=store-123&token=wss://...
 */
function App() {
  return (
    <div className="App">
      <AiViewerPage />
    </div>
  );
}

export default App;
