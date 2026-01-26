import { Routes, Route, Navigate } from 'react-router-dom';
import { DashboardPage } from '@/pages/dashboard';
import { TimelinePage } from '@/pages/timeline';
import { RecordsPage } from '@/pages/records';
import { RecordDetailPage } from '@/pages/record-detail';
import { SettingsPage } from '@/pages/settings';
import { Login } from '@/pages/login';
import { SignUp } from '@/pages/signup';
import { VideoViewerPage } from '@/pages/video-viewer';

export function AppRoutes() {
  const isLoggedIn = localStorage.getItem('isLoggedIn') === 'true';

  // 개발용: 모든 경로를 개방합니다.
  return (
    <Routes>
      {/* 1. 첫 접속(/) 시 로그인 페이지가 궁금하면 /login으로, 대시보드가 궁금하면 /dashboard로 설정하세요 */}
      <Route path="/" element={<Navigate to="/login" replace />} />

      {/* 2. 로그인 페이지 */}
      <Route path="/login" element={<Login />} />

      {/* 3. 회원가입 페이지 */}
      <Route path="/signup" element={<SignUp />} />

      {/* 4. 사이드바가 있는 일반 페이지들 (조건 없이 접속 가능) */}
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/timeline" element={<TimelinePage />} />
      <Route path="/records" element={<RecordsPage />} />
      <Route path="/records/:videoId" element={<RecordDetailPage />} />
      <Route path="/settings" element={<Navigate to="/settings/general" replace />} />
      <Route path="/settings/general" element={<SettingsPage />} />
      <Route path="/settings/camera" element={<SettingsPage />} />
      <Route path="/video-viewer/:eventId" element={<VideoViewerPage />} />

      {/* 5. 잘못된 경로는 대시보드로 이동 */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
  // return (
  //   <Routes>
  //     {/* 1. 첫 접속(/) 처리 */}
  //     <Route 
  //       path="/" 
  //       element={isLoggedIn ? <Navigate to="/dashboard" replace /> : <Navigate to="/login" replace />} 
  //     />

  //     {/* 2. 로그인 & 회원가입: 이미 로그인했다면 대시보드로 리다이렉트 */}
  //     <Route 
  //       path="/login" 
  //       element={isLoggedIn ? <Navigate to="/dashboard" replace /> : <Login />} 
  //     />
  //     <Route
  //       path="/signup"
  //       element={isLoggedIn ? <Navigate to="/dashboard" replace /> : <SignUp />}
  //     />

  //     {/* 3. 인증이 필요한 모든 경로에 체크 로직 적용 */}
  //     <Route 
  //       path="/dashboard" 
  //       element={isLoggedIn ? <DashboardPage /> : <Navigate to="/login" replace />} 
  //     />
  //     <Route 
  //       path="/timeline" 
  //       element={isLoggedIn ? <TimelinePage /> : <Navigate to="/login" replace />} 
  //     />
  //     <Route 
  //       path="/records" 
  //       element={isLoggedIn ? <RecordsPage /> : <Navigate to="/login" replace />} 
  //     />
  //     <Route 
  // path="/settings" 
  //       element={isLoggedIn ? <SettingsPage /> : <Navigate to="/login" replace />} 
  //     />

  //     {/* 4. 그 외 잘못된 경로는 모두 홈으로 */}
  //     <Route path="*" element={<Navigate to="/" replace />} />
  //   </Routes>
  // );
}