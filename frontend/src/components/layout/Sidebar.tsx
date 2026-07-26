import { NavLink } from 'react-router-dom';
import { Shield, Users, Key, LogIn, ClipboardList, LayoutDashboard, UserCircle } from 'lucide-react';
import { useAuth } from '../../lib/auth';
import { PermissionGate } from '../guards/PermissionGate';

const adminNav = [
  { to: '/admin', label: 'Dashboard', icon: LayoutDashboard, permission: 'admin.access' },
  { to: '/admin/users', label: 'Usuarios', icon: Users, permission: 'users.manage' },
  { to: '/admin/roles', label: 'Roles', icon: Key, permission: 'roles.manage' },
  { to: '/admin/sessions', label: 'Sesiones', icon: LogIn, permission: 'users.manage' },
  { to: '/admin/audit', label: 'Auditoría', icon: ClipboardList, permission: 'audit.read' },
];

const userNav = [
  { to: '/app/profile', label: 'Mi Perfil', icon: UserCircle, permission: 'self.profile' },
  { to: '/app/sessions', label: 'Mis Sesiones', icon: LogIn, permission: 'self.sessions' },
];

export function Sidebar() {
  const { user } = useAuth();
  if (!user) return null;

  const isAdmin = user.permissions.includes('admin.access') || user.permissions.includes('users.manage');

  return (
    <aside className="flex h-full w-64 flex-col border-r border-gray-200 bg-white">
      <div className="flex items-center gap-2 border-b border-gray-200 px-6 py-4">
        <Shield className="h-6 w-6 text-blue-600" />
        <span className="text-lg font-bold text-gray-900">Smalkop</span>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {isAdmin && (
          <>
            <p className="px-3 text-xs font-semibold uppercase tracking-wider text-gray-400">Administración</p>
            {adminNav.map((item) => (
              <PermissionGate key={item.to} permission={item.permission}>
                <NavLink
                  to={item.to}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                      isActive ? 'bg-blue-50 text-blue-700' : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                    }`
                  }
                >
                  <item.icon className="h-4 w-4" />
                  {item.label}
                </NavLink>
              </PermissionGate>
            ))}
          </>
        )}

        <p className="px-3 pt-4 text-xs font-semibold uppercase tracking-wider text-gray-400">Mi Cuenta</p>
        {userNav.map((item) => (
          <PermissionGate key={item.to} permission={item.permission}>
            <NavLink
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  isActive ? 'bg-blue-50 text-blue-700' : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`
              }
            >
              <item.icon className="h-4 w-4" />
              {item.label}
            </NavLink>
          </PermissionGate>
        ))}
      </nav>
    </aside>
  );
}
