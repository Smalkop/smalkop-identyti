import { useState, useEffect } from 'react';
import { Select } from '../../components/ui/Select';
import { Table } from '../../components/ui/Table';
import api from '../../lib/api';
import type { AuditLogEntry, AuditLogResponse } from '../../types/audit';

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('es-PY');
}

const eventTypes = [
  { value: '', label: 'Todos' },
  { value: 'user_registered', label: 'Registro' },
  { value: 'user_logged_in', label: 'Login' },
  { value: 'user_logged_out', label: 'Logout' },
  { value: 'email_verified', label: 'Email verificado' },
  { value: 'password_reset', label: 'Reset de contraseña' },
  { value: 'session_revoked', label: 'Sesión revocada' },
];

export function AuditLogsPage() {
  const [data, setData] = useState<AuditLogResponse | null>(null);
  const [eventType, setEventType] = useState('');

  async function load() {
    const params: Record<string, string | number> = { skip: 0, limit: 50 };
    if (eventType) params.event_type = eventType;
    const res = await api.get<AuditLogResponse>('/audit/logs', { params });
    setData(res.data);
  }

  useEffect(() => { load(); }, [eventType]);

  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Auditoría</h1>

      <div className="mb-4 max-w-xs">
        <Select
          value={eventType}
          onChange={(e) => setEventType(e.target.value)}
          options={eventTypes}
        />
      </div>

      <Table<AuditLogEntry>
        columns={[
          { key: 'timestamp', header: 'Fecha', render: (l) => formatDate(l.timestamp) },
          { key: 'event_type', header: 'Evento' },
          { key: 'user_id', header: 'Usuario', render: (l) => l.user_id ? l.user_id.slice(0, 8) + '...' : '-' },
          { key: 'ip_address', header: 'IP', render: (l) => l.ip_address ?? '-' },
          { key: 'metadata_json', header: 'Metadatos', render: (l) => l.metadata_json ? JSON.stringify(l.metadata_json) : '-' },
        ]}
        data={data?.items ?? []}
        emptyMessage="No hay registros de auditoría"
      />

      {data && (
        <p className="mt-2 text-sm text-gray-500">{data.total} registro{data.total !== 1 ? 's' : ''}</p>
      )}
    </div>
  );
}
