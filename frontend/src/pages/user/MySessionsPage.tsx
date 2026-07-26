import { useState, useEffect } from 'react';
import { Trash2 } from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Table } from '../../components/ui/Table';
import api from '../../lib/api';
import type { SessionRead } from '../../types/role';

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('es-PY');
}

export function MySessionsPage() {
  const [sessions, setSessions] = useState<SessionRead[]>([]);
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      const res = await api.get('/sessions');
      setSessions(res.data);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function revoke(id: string) {
    await api.delete(`/sessions/${id}`);
    setSessions((prev) => prev.filter((s) => s.id !== id));
  }

  if (loading) return <div className="text-gray-500">Cargando...</div>;

  return (
    <div className="mx-auto max-w-3xl">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Mis Sesiones</h1>
      <Table
        columns={[
          { key: 'id', header: 'ID', render: (s: SessionRead) => s.id.slice(0, 8) + '...' },
          { key: 'created_at', header: 'Creada', render: (s: SessionRead) => formatDate(s.created_at) },
          { key: 'expires_at', header: 'Expira', render: (s: SessionRead) => formatDate(s.expires_at) },
          { key: 'device_info', header: 'Dispositivo', render: (s: SessionRead) => s.device_info ?? '-' },
          { key: 'actions', header: '', render: (s: SessionRead) => (
            <Button variant="danger" size="sm" onClick={() => revoke(s.id)}>
              <Trash2 className="h-4 w-4" />
            </Button>
          )},
        ]}
        data={sessions.filter((s) => !s.revoked)}
        emptyMessage="No tenés sesiones activas"
      />
    </div>
  );
}
