import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { Shield } from 'lucide-react';
import { useAuth } from '../../lib/auth';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';

export function RegisterPage() {
  const { register } = useAuth();
  const [form, setForm] = useState({ full_name: '', email: '', cedula: '', password: '', phone: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');

  function update(field: string, value: string) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await register(form);
      setSuccess('Registro exitoso. Revisá tu email para verificar la cuenta.');
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setError(typeof detail === 'string' ? detail : 'Error al registrarse');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 text-center">
          <Shield className="mx-auto h-10 w-10 text-blue-600" />
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Crear cuenta</h1>
        </div>

        <form onSubmit={handleSubmit} className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          {error && <div className="mb-4 rounded-lg bg-red-50 px-4 py-2 text-sm text-red-700">{error}</div>}
          {success && <div className="mb-4 rounded-lg bg-green-50 px-4 py-2 text-sm text-green-700">{success}</div>}

          <div className="space-y-4">
            <Input label="Nombre completo" value={form.full_name} onChange={(e) => update('full_name', e.target.value)} required />
            <Input label="Email" type="email" value={form.email} onChange={(e) => update('email', e.target.value)} required />
            <Input label="Cédula" value={form.cedula} onChange={(e) => update('cedula', e.target.value)} required placeholder="12345678" />
            <Input label="Teléfono" type="tel" value={form.phone} onChange={(e) => update('phone', e.target.value)} />
            <Input label="Contraseña" type="password" value={form.password} onChange={(e) => update('password', e.target.value)} required />
          </div>

          <Button type="submit" loading={loading} className="mt-4 w-full">
            Registrarse
          </Button>

          <p className="mt-4 text-center text-sm text-gray-500">
            ¿Ya tenés cuenta?{' '}
            <Link to="/login" className="text-blue-600 hover:underline">Iniciar sesión</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
