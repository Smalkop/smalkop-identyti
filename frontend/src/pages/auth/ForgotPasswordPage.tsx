import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { Shield } from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';
import api from '../../lib/api';

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await api.post('/auth/forgot-password', { email });
      setSent(true);
    } catch {
      setError('Error al procesar la solicitud');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 text-center">
          <Shield className="mx-auto h-10 w-10 text-blue-600" />
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Recuperar contraseña</h1>
        </div>

        <form onSubmit={handleSubmit} className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          {error && <div className="mb-4 rounded-lg bg-red-50 px-4 py-2 text-sm text-red-700">{error}</div>}
          {sent && (
            <div className="mb-4 rounded-lg bg-green-50 px-4 py-2 text-sm text-green-700">
              Si el email existe, recibirás instrucciones para recuperar tu contraseña.
            </div>
          )}

          <Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />

          <Button type="submit" loading={loading} className="mt-4 w-full">
            Enviar instrucciones
          </Button>

          <p className="mt-4 text-center text-sm text-gray-500">
            <Link to="/login" className="text-blue-600 hover:underline">Volver al inicio de sesión</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
