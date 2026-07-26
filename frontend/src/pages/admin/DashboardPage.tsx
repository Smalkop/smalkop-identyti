import { useState, useEffect } from 'react';
import { Users, Key, LogIn, ClipboardList } from 'lucide-react';
import api from '../../lib/api';
import type { UserListResponse } from '../../types/user';

function StatCard({ icon: Icon, label, value, color }: { icon: any; label: string; value: number | string; color: string }) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
      <div className="flex items-center gap-4">
        <div className={`rounded-lg p-3 ${color}`}>
          <Icon className="h-6 w-6 text-white" />
        </div>
        <div>
          <p className="text-sm text-gray-500">{label}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
      </div>
    </div>
  );
}

export function DashboardPage() {
  const [stats, setStats] = useState({ users: 0 });

  useEffect(() => {
    api.get<UserListResponse>('/users?limit=1').then((res) => {
      setStats({ users: res.data.total });
    }).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Dashboard</h1>
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={Users} label="Usuarios" value={stats.users} color="bg-blue-600" />
        <StatCard icon={Key} label="Roles" value={4} color="bg-purple-600" />
        <StatCard icon={LogIn} label="Sesiones activas" value="-" color="bg-green-600" />
        <StatCard icon={ClipboardList} label="Audit logs" value="-" color="bg-orange-600" />
      </div>
    </div>
  );
}
