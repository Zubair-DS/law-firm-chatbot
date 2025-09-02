'use client';

import { useState } from 'react';
import { useAuth } from '@/hooks/useAuth';
import { LoadingSpinner } from '@/components/shared/LoadingSpinner';
import type { LoginRequest } from '@/types/auth.types';

export function LoginForm() {
  const { login } = useAuth();
  const [credentials, setCredentials] = useState<LoginRequest>({ email: '', password: '' });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      await login(credentials);
    } catch (err: any) {
      setError(err.message || 'Login failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setCredentials(prev => ({ ...prev, [name]: value }));
  };

  const fillDemoUser = () => setCredentials({ email: 'demo@firm.com', password: 'demo123' });
  const fillDemoAdmin = () => setCredentials({ email: 'admin@firm.com', password: 'admin123' });

  return (
    <div className="legal-card">
  <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label htmlFor="email" className="block legal-caption-sm font-medium mb-2">Email Address</label>
          <input
            id="email"
            name="email"
            type="email"
            required
            className="legal-input"
            placeholder="Enter your email"
            value={credentials.email}
            onChange={handleChange}
            disabled={isLoading}
          />
        </div>
        <div>
          <label htmlFor="password" className="block legal-caption-sm font-medium mb-2">Password</label>
          <input
            id="password"
            name="password"
            type="password"
            required
            className="legal-input"
            placeholder="Enter your password"
            value={credentials.password}
            onChange={handleChange}
            disabled={isLoading}
          />
        </div>

        {error && (
          <div className="p-3 rounded-lg bg-red-50 border border-red-200">
            <p className="text-sm text-red-600">{error}</p>
          </div>
        )}

        <button
          type="submit"
          disabled={isLoading}
          className="w-full btn-legal-primary flex items-center justify-center"
        >
          {isLoading ? (
            <>
              <LoadingSpinner size="small" className="mr-2" />
              Signing In...
            </>
          ) : (
            'Sign In'
          )}
        </button>
        <div className="grid grid-cols-2 gap-3">
          <button type="button" onClick={fillDemoUser} disabled={isLoading} className="btn-secondary text-xs">Demo User</button>
          <button type="button" onClick={fillDemoAdmin} disabled={isLoading} className="btn-secondary text-xs">Demo Admin</button>
        </div>
      </form>

      <div className="mt-6 text-center">
  <p className="legal-caption">Need help? Contact your system administrator.</p>
  <p className="legal-caption-xs mt-2 text-gray-500">Demo: demo@firm.com / demo123 | Admin: admin@firm.com / admin123</p>
      </div>
    </div>
  );
}
