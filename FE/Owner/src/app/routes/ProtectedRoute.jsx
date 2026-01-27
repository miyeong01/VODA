import { Navigate } from 'react-router-dom';
import { useAuthStore } from '@/features/auth/model/useAuthStore';


/**
 * 인증이 필요한 페이지를 보호하는 컴포넌트
 * - 로그인하지 않은 사용자는 로그인 페이지로 리다이렉트
 */
export function ProtectedRoute({ children }) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return children;
}

