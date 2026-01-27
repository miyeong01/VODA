import { Routes, Route, Navigate } from 'react-router-dom';
import { DashboardPage } from '@/pages/dashboard';
import { TimelinePage } from '@/pages/timeline';
import { RecordsPage } from '@/pages/records';
import { RecordDetailPage } from '@/pages/record-detail';
import { SettingsPage } from '@/pages/settings';
import { Login } from '@/pages/login';
import { SignUp } from '@/pages/signup';
import { VideoViewerPage } from '@/pages/video-viewer';
import { ProtectedRoute } from './ProtectedRoute';
import { useAuthStore } from '@/features/auth/model/useAuthStore';

export function AppRoutes() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return (
    <Routes>
      {/* 1. 첫 접속(/) 처리 - 로그인 상태에 따라 분기 */}
      <Route
        path="/"
        element={isAuthenticated ? <Navigate to="/dashboard" replace /> : <Navigate to="/login" replace />}
      />

      {/* 2. 로그인 페이지 - 이미 로그인했으면 대시보드로 */}
      <Route
        path="/login"
        element={isAuthenticated ? <Navigate to="/dashboard" replace /> : <Login />}
      />

      {/* 3. 회원가입 페이지 - 이미 로그인했으면 대시보드로 */}
      <Route
        path="/signup"
        element={isAuthenticated ? <Navigate to="/dashboard" replace /> : <SignUp />}
      />

      {/* 4. 인증이 필요한 페이지들 */}
      <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
      <Route path="/timeline" element={<ProtectedRoute><TimelinePage /></ProtectedRoute>} />
      <Route path="/records" element={<ProtectedRoute><RecordsPage /></ProtectedRoute>} />
      <Route path="/records/:videoId" element={<ProtectedRoute><RecordDetailPage /></ProtectedRoute>} />
      <Route path="/settings" element={<ProtectedRoute><Navigate to="/settings/general" replace /></ProtectedRoute>} />
      <Route path="/settings/general" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
      <Route path="/settings/camera" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
      <Route path="/video-viewer/:eventId" element={<ProtectedRoute><VideoViewerPage /></ProtectedRoute>} />

      {/* 5. 잘못된 경로는 홈으로 이동 */}
      <Route path="*" element={<Navigate to="/" replace />} />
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