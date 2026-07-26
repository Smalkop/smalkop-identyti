import { useState, useEffect, type FormEvent } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';
import { Select } from '../../components/ui/Select';
import { Badge } from '../../components/ui/Badge';
import api from '../../lib/api';
import type { UserRead } from '../../types';

const statusOptions = [
  { value: 'active', label: 'Activo' },
  { value: 'inactive', label: 'Inactivo' },
  { value: 'suspended', label: 'Suspendido' },
];

export function UserDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [user, setUser] = useState<UserRead | null>(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [form, setForm] = useState<Record<string, string>>({});

  useEffect(() => {
    api.get(`/users/${id}`).catch(() => api.get('/users/me')).then((res) => {
      setUser(res.data);
      setForm({
        full_name: res.data.full_name,
        email: res.data.email,
        cedula: res.data.cedula,
        phone: res.data.phone ?? '',
        status: res.data.status,
      });
    }).catch(() => navigate('/admin/users'));
  }, [id]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    try {
      const res = await api.patch(`/users/${user!.id}`, form);
      setUser(res.data);
      setMessage('Usuario actualizado');
    } catch {
      setMessage('Error al actualizar');
    } finally {
      setSaving(false);
    }
  }

  if (!user) return <div className="text-gray-500">Cargando...</div>;

  return (
    <div className="mx-auto max-w-2xl">
      <button onClick={() => navigate('/admin/users')} className="mb-4 text-sm text-blue-600 hover:underline">&larr; Volver</button>
      <h1 className="mb-6 text-2xl font-bold text-gray-900">{user.full_name}</h1>

      {message && (
        <div className={`mb-4 rounded-lg px-4 py-2 text-sm ${message.includes('Error') ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'}`}>
          {message}
        </div>
      )}

      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="mb-4 flex gap-2">
          <Badge>{user.status}</Badge>
          {user.email_verified && <Badge variant="success">Email verificado</Badge>}
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input label="Nombre" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          <Input label="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <Input label="Cédula" value={form.cedula} onChange={(e) => setForm({ ...form, cedula: e.target.value })} />
          <Input label="Teléfono" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          <Select label="Estado" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })} options={statusOptions} />

          <div className="pt-4">
            <p className="mb-2 text-sm font-medium text-gray-700">Roles actuales</p>
            <div className="flex flex-wrap gap-2">
              {user.roles.map((r) => (
                <Badge key={r.id} variant="info">{r.name}</Badge>
              ))}
            </div>
          </div>

          <div className="flex gap-3 pt-4">
            <Button type="submit" loading={saving}>Guardar cambios</Button>
            <Button type="button" variant="secondary" onClick={() => navigate('/admin/users')}>Cancelar</Button>
          </div>
        </form>
      </div>
    </div>
  );
}
