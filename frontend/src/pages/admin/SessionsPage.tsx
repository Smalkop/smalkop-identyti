import { useState, useEffect } from 'react';
import { Trash2 } from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Table } from '../../components/ui/Table';
import api from '../../lib/api';
import type { SessionRead } from '../../types/role';

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('es-PY');
}

export function SessionsPage() {
  const [sessions, setSessions] = useState<SessionRead[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/sessions?user_id=all').then((res) => {
      setSessions(res.data);
    }).catch(() => {
      api.get('/sessions').then((res) => setSessions(res.data));
    }).finally(() => setLoading(false));
  }, []);

  async function revoke(id: string) {
    await api.delete(`/sessions/${id}`);
    setSessions((prev) => prev.filter((s) => s.id !== id));
  }

  if (loading) return <div className="text-gray-500">Cargando...</div>;

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Sesiones Activas</h1>
      <Table<SessionRead>
        columns={[
          { key: 'id', header: 'ID', render: (s) => s.id.slice(0, 8) + '...' },
          { key: 'created_at', header: 'Creada', render: (s) => formatDate(s.created_at) },
          { key: 'expires_at', header: 'Expira', render: (s) => formatDate(s.expires_at) },
          { key: 'device_info', header: 'Dispositivo', render: (s) => s.device_info ?? '-' },
          { key: 'revoked', header: 'Revocada', render: (s) => s.revoked ? 'Sí' : 'No' },
          { key: 'actions', header: '', render: (s) => (
            !s.revoked ? (
              <Button variant="danger" size="sm" onClick={() => revoke(s.id)}>
                <Trash2 className="h-4 w-4" />
              </Button>
            ) : null
          )},
        ]}
        data={sessions}
        emptyMessage="No hay sesiones"
      />
    </div>
  );
}
