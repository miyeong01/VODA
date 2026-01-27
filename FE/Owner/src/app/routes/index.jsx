import { Routes, Route, Navigate } from 'react-router-dom';
import { DashboardPage } from '@/pages/dashboard';
import { TimelinePage } from '@/pages/timeline';
import { RecordsPage } from '@/pages/records';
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

<<<<<<< HEAD
<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> a91d6105 (REFATOR[#52] setting 라우터 추가)
=======
>>>>>>> develop
      {/* 4. 인증이 필요한 페이지들 */}
      <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
      <Route path="/timeline" element={<ProtectedRoute><TimelinePage /></ProtectedRoute>} />
      <Route path="/records" element={<ProtectedRoute><RecordsPage /></ProtectedRoute>} />
<<<<<<< HEAD
<<<<<<< HEAD
      <Route path="/settings" element={<Navigate to="/settings/general" replace />} />
      <Route path="/settings/general" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
      <Route path="/settings/camera" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
      <Route path="/video-viewer/:eventId" element={<ProtectedRoute><VideoViewerPage /></ProtectedRoute>} />
=======
      {/* 4. 사이드바가 있는 일반 페이지들 (조건 없이 접속 가능) */}
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/timeline" element={<TimelinePage />} />
      <Route path="/records" element={<RecordsPage />} />
      <Route path="/settings" element={<Navigate to="/settings/general" replace />} />
      <Route path="/settings/general" element={<SettingsPage />} />
      <Route path="/settings/camera" element={<SettingsPage />} />
      <Route path="/video-viewer/:eventId" element={<VideoViewerPage />} />
>>>>>>> e72cef95 (FEAT[#52] 설정 사이드바 수정)
=======
      <Route path="/settings" element={<Navigate to="/settings/general" replace />} />
      <Route path="/settings/general" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
      <Route path="/settings/camera" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
      <Route path="/video-viewer/:eventId" element={<ProtectedRoute><VideoViewerPage /></ProtectedRoute>} />
>>>>>>> a91d6105 (REFATOR[#52] setting 라우터 추가)
=======
      <Route path="/settings" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
      <Route path="/video-viewer/:eventId" element={<ProtectedRoute><VideoViewerPage /></ProtectedRoute>} />
>>>>>>> develop

      {/* 5. 잘못된 경로는 홈으로 이동 */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}