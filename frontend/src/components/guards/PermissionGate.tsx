import type { ReactNode } from 'react';
import { useAuth } from '../../lib/auth';

interface PermissionGateProps {
  permission: string;
  children: ReactNode;
  fallback?: ReactNode;
}

export function PermissionGate({ permission, children, fallback = null }: PermissionGateProps) {
  const { user } = useAuth();
  if (!user) return null;
  if (user.permissions.includes(permission)) return <>{children}</>;
  return <>{fallback}</>;
}
