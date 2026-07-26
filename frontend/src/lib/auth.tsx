import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import api, { setTokens, clearTokens } from './api';

interface AuthUser {
  id: string;
  full_name: string;
  email: string;
  cedula: string;
  phone: string | null;
  phone_verified: boolean;
  email_verified: boolean;
  preferred_language: string;
  status: string;
  roles: { id: string; name: string }[];
  permissions: string[];
}

interface AuthContextType {
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (data: Record<string, unknown>) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchUser = async () => {
    try {
      const [meRes, permsRes] = await Promise.all([
        api.get('/users/me'),
        api.get('/users/me/permissions'),
      ]);
      setUser({ ...meRes.data, permissions: permsRes.data.permissions });
    } catch {
      clearTokens();
      setUser(null);
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('refresh_token');
    if (token) {
      api
        .post('/auth/refresh', { refresh_token: token })
        .then((res) => {
          setTokens(res.data.access_token, token);
          return fetchUser();
        })
        .catch(() => {
          clearTokens();
          setUser(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email: string, password: string) => {
    const res = await api.post('/auth/login', { email, password });
    setTokens(res.data.access_token, res.data.refresh_token);
    await fetchUser();
  };

  const register = async (data: Record<string, unknown>) => {
    await api.post('/auth/register', data);
  };

  const logout = async () => {
    try {
      await api.post('/auth/logout', { refresh_token: localStorage.getItem('refresh_token') });
    } catch { /* ignore */ }
    clearTokens();
    setUser(null);
  };

  const refreshUser = fetchUser;

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be inside AuthProvider');
  return ctx;
}
