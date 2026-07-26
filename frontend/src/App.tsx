import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './lib/auth';
import { ProtectedRoute } from './components/guards/ProtectedRoute';
import { AdminLayout } from './components/layout/AdminLayout';
import { LoginPage } from './pages/auth/LoginPage';
import { RegisterPage } from './pages/auth/RegisterPage';
import { ForgotPasswordPage } from './pages/auth/ForgotPasswordPage';
import { DashboardPage } from './pages/admin/DashboardPage';
import { UsersListPage } from './pages/admin/UsersListPage';
import { UserDetailPage } from './pages/admin/UserDetailPage';
import { RolesListPage } from './pages/admin/RolesListPage';
import { RoleDetailPage } from './pages/admin/RoleDetailPage';
import { SessionsPage } from './pages/admin/SessionsPage';
import { AuditLogsPage } from './pages/admin/AuditLogsPage';
import { ProfilePage } from './pages/user/ProfilePage';
import { MySessionsPage } from './pages/user/MySessionsPage';
import { ChangePasswordPage } from './pages/user/ChangePasswordPage';

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route element={<ProtectedRoute />}>
            <Route element={<AdminLayout />}>
              <Route path="/admin" element={<DashboardPage />} />
              <Route path="/admin/users" element={<UsersListPage />} />
              <Route path="/admin/users/:id" element={<UserDetailPage />} />
              <Route path="/admin/roles" element={<RolesListPage />} />
              <Route path="/admin/roles/:id" element={<RoleDetailPage />} />
              <Route path="/admin/sessions" element={<SessionsPage />} />
              <Route path="/admin/audit" element={<AuditLogsPage />} />
              <Route path="/app/profile" element={<ProfilePage />} />
              <Route path="/app/password" element={<ChangePasswordPage />} />
              <Route path="/app/sessions" element={<MySessionsPage />} />
            </Route>
          </Route>
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
