import { createBrowserRouter, Navigate } from 'react-router-dom';
import { ProtectedRoute } from '../components/guards/ProtectedRoute';
import { AdminLayout } from '../components/layout/AdminLayout';
import { LoginPage } from '../pages/auth/LoginPage';
import { RegisterPage } from '../pages/auth/RegisterPage';
import { ForgotPasswordPage } from '../pages/auth/ForgotPasswordPage';
import { DashboardPage } from '../pages/admin/DashboardPage';
import { UsersListPage } from '../pages/admin/UsersListPage';
import { UserDetailPage } from '../pages/admin/UserDetailPage';
import { RolesListPage } from '../pages/admin/RolesListPage';
import { RoleDetailPage } from '../pages/admin/RoleDetailPage';
import { SessionsPage } from '../pages/admin/SessionsPage';
import { AuditLogsPage } from '../pages/admin/AuditLogsPage';
import { ProfilePage } from '../pages/user/ProfilePage';
import { MySessionsPage } from '../pages/user/MySessionsPage';
import { ChangePasswordPage } from '../pages/user/ChangePasswordPage';

export const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  { path: '/register', element: <RegisterPage /> },
  { path: '/forgot-password', element: <ForgotPasswordPage /> },
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <AdminLayout />,
        children: [
          { path: '/admin', element: <DashboardPage /> },
          { path: '/admin/users', element: <UsersListPage /> },
          { path: '/admin/users/:id', element: <UserDetailPage /> },
          { path: '/admin/roles', element: <RolesListPage /> },
          { path: '/admin/roles/:id', element: <RoleDetailPage /> },
          { path: '/admin/sessions', element: <SessionsPage /> },
          { path: '/admin/audit', element: <AuditLogsPage /> },
          { path: '/app/profile', element: <ProfilePage /> },
          { path: '/app/password', element: <ChangePasswordPage /> },
          { path: '/app/sessions', element: <MySessionsPage /> },
        ],
      },
    ],
  },
  { path: '*', element: <Navigate to="/login" replace /> },
]);
