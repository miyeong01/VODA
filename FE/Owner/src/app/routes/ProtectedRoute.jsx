import { Navigate } from 'react-router-dom';
import { useAuthStore } from '@/features/auth/model/useAuthStore';

export function ProtectedRoute({ children }) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  return isAuthenticated ? children : <Navigate to="/login" replace />;
}
