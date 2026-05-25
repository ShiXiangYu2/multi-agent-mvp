import { Navigate } from 'react-router-dom';

function isAuthenticated(): boolean {
  return !!localStorage.getItem('platform_token');
}

export default function AuthGuard({ children }: { children: JSX.Element }): JSX.Element {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  return children;
}
