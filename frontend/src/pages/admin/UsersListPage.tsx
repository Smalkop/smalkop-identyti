import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Input } from '../../components/ui/Input';
import { Table } from '../../components/ui/Table';
import { Badge } from '../../components/ui/Badge';
import api from '../../lib/api';
import type { UserListResponse, UserRead } from '../../types/user';

export function UsersListPage() {
  const navigate = useNavigate();
  const [data, setData] = useState<UserListResponse | null>(null);
  const [search, setSearch] = useState('');

  async function load() {
    const params: Record<string, string | number> = { skip: 0, limit: 50 };
    if (search) params.search = search;
    const res = await api.get<UserListResponse>('/users', { params });
    setData(res.data);
  }

  useEffect(() => { load(); }, [search]);

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Usuarios</h1>
      </div>

      <div className="mb-4">
        <Input placeholder="Buscar por nombre, email o cédula..." value={search} onChange={(e) => setSearch(e.target.value)} />
      </div>

      <Table<UserRead>
        columns={[
          { key: 'full_name', header: 'Nombre' },
          { key: 'email', header: 'Email' },
          { key: 'cedula', header: 'Cédula' },
          { key: 'status', header: 'Estado', render: (u) => <Badge>{u.status}</Badge> },
          { key: 'roles', header: 'Roles', render: (u) => u.roles.map((r) => r.name).join(', ') },
          { key: 'created_at', header: 'Creado', render: (u) => new Date(u.created_at).toLocaleDateString('es-PY') },
        ]}
        data={data?.items ?? []}
        onRowClick={(u) => navigate(`/admin/users/${u.id}`)}
        emptyMessage="No se encontraron usuarios"
      />

      {data && (
        <p className="mt-2 text-sm text-gray-500">
          {data.total} usuario{data.total !== 1 ? 's' : ''} en total
        </p>
      )}
    </div>
  );
}
