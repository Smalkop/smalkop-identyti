import { useState, type FormEvent } from 'react';
import { User } from 'lucide-react';
import { useAuth } from '../../lib/auth';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';
import api from '../../lib/api';

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [form, setForm] = useState({ full_name: user?.full_name ?? '', phone: user?.phone ?? '' });

  if (!user) return null;
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    try {
      await api.patch('/users/me', form);
      await refreshUser();
      setMessage('Perfil actualizado');
    } catch {
      setMessage('Error al actualizar');
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Mi Perfil</h1>

      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="mb-6 flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-blue-100">
            <User className="h-8 w-8 text-blue-600" />
          </div>
          <div>
            <p className="text-lg font-semibold text-gray-900">{user?.full_name}</p>
            <p className="text-sm text-gray-500">{user?.email}</p>
          </div>
        </div>

        {message && (
          <div className={`mb-4 rounded-lg px-4 py-2 text-sm ${message === 'Perfil actualizado' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
            {message}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input label="Nombre completo" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          <Input label="Email" value={user?.email ?? ''} disabled />
          <Input label="Cédula" value={user?.cedula ?? ''} disabled />
          <Input label="Teléfono" value={form.phone ?? ''} onChange={(e) => setForm({ ...form, phone: e.target.value })} />

          <div className="flex gap-2">
            <Input label="Idioma" value={user?.preferred_language === 'gn' ? 'Guaraní' : 'Español'} disabled />
            <Input label="Estado" value={user?.status ?? ''} disabled />
          </div>

          <Button type="submit" loading={saving}>Guardar cambios</Button>
        </form>
      </div>
    </div>
  );
}
