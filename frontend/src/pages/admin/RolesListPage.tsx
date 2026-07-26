import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Table } from '../../components/ui/Table';
import { Badge } from '../../components/ui/Badge';
import api from '../../lib/api';
import type { RoleRead } from '../../types/role';

export function RolesListPage() {
  const navigate = useNavigate();
  const [roles, setRoles] = useState<RoleRead[]>([]);

  useEffect(() => {
    api.get<RoleRead[]>('/roles').then((res) => setRoles(res.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Roles y Permisos</h1>

      <Table<RoleRead>
        columns={[
          { key: 'name', header: 'Nombre' },
          { key: 'description', header: 'Descripción', render: (r) => r.description ?? '-' },
          { key: 'is_system', header: 'Sistema', render: (r) => r.is_system ? <Badge variant="info">Sistema</Badge> : '-' },
          { key: 'permissions', header: 'Permisos', render: (r) => r.permissions.map((p) => p.name).join(', ') },
        ]}
        data={roles}
        onRowClick={(r) => navigate(`/admin/roles/${r.id}`)}
        emptyMessage="No hay roles"
      />
    </div>
  );
}
