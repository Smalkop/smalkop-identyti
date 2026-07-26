import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/Button';
import { Badge } from '../../components/ui/Badge';
import api from '../../lib/api';
import type { RoleRead, PermissionRead } from '../../types/role';

export function RoleDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [role, setRole] = useState<RoleRead | null>(null);
  const [allPerms, setAllPerms] = useState<PermissionRead[]>([]);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    Promise.all([
      api.get('/roles'),
      api.get('/roles/permissions'),
    ]).then(([rRes, pRes]) => {
      const roles = rRes.data as RoleRead[];
      const found = roles.find((r: RoleRead) => r.id === id);
      setRole(found ?? null);
      setAllPerms(pRes.data);
      if (found) setSelected(new Set(found.permissions.map((p) => p.id)));
    }).catch(() => navigate('/admin/roles'));
  }, [id]);

  async function togglePerm(permId: string) {
    const next = new Set(selected);
    if (next.has(permId)) next.delete(permId);
    else next.add(permId);
    setSelected(next);
  }

  async function save() {
    if (!role?.is_system) return;
    setSaving(true);
    setMessage('');
    try {
      await api.patch(`/roles/${role!.id}`, { permission_ids: Array.from(selected) });
      setMessage('Rol actualizado');
    } catch {
      setMessage('Error al actualizar');
    } finally {
      setSaving(false);
    }
  }

  if (!role) return <div className="text-gray-500">Cargando...</div>;

  return (
    <div className="mx-auto max-w-3xl">
      <button onClick={() => navigate('/admin/roles')} className="mb-4 text-sm text-blue-600 hover:underline">&larr; Volver</button>
      <h1 className="mb-6 text-2xl font-bold text-gray-900">{role.name}</h1>

      {message && (
        <div className={`mb-4 rounded-lg px-4 py-2 text-sm ${message.includes('Error') ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'}`}>
          {message}
        </div>
      )}

      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <p className="mb-1 text-sm text-gray-500">{role.description ?? 'Sin descripción'}</p>
        {role.is_system && <Badge variant="info">Rol del sistema</Badge>}

        {!role.is_system && (
          <p className="mt-2 text-sm text-yellow-600">Los roles personalizados se editan desde el backend.</p>
        )}

        {role.is_system && (
          <>
            <div className="mt-6 space-y-2">
              {allPerms.map((perm) => (
                <label key={perm.id} className="flex cursor-pointer items-center gap-3 rounded-lg border border-gray-200 px-4 py-3 hover:bg-gray-50">
                  <input
                    type="checkbox"
                    checked={selected.has(perm.id)}
                    onChange={() => togglePerm(perm.id)}
                    className="h-4 w-4 rounded border-gray-300 text-blue-600"
                  />
                  <div>
                    <p className="text-sm font-medium text-gray-900">{perm.name}</p>
                    {perm.description && <p className="text-xs text-gray-500">{perm.description}</p>}
                  </div>
                </label>
              ))}
            </div>

            <Button onClick={save} loading={saving} className="mt-6">Guardar permisos</Button>
          </>
        )}
      </div>
    </div>
  );
}
