'use client';

import { useState, useEffect, createContext, useContext, ReactNode } from 'react';
import { User, LoginRequest, AuthTokens, LoginResponse } from '@/types/auth.types';
import { api } from '@/lib/api';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => void;
  refreshToken: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);
export { AuthContext };

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const isAuthenticated = !!user;

  const login = async (credentials: LoginRequest): Promise<void> => {
    try {
      setIsLoading(true);
      
      // Mock login for development
      if (credentials.email === 'demo@firm.com' && credentials.password === 'demo123') {
        const mockUser: User = {
          id: '1',
          email: 'demo@firm.com',
          name: 'Demo User',
          role: 'user',
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        };
        setUser(mockUser);
        localStorage.setItem('authToken', 'mock-token-user');
        return;
      }
      
      if (credentials.email === 'admin@firm.com' && credentials.password === 'admin123') {
        const mockAdmin: User = {
          id: '2',
          email: 'admin@firm.com',
          name: 'Admin User',
          role: 'admin',
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        };
        setUser(mockAdmin);
        localStorage.setItem('authToken', 'mock-token-admin');
        return;
      }

      // For real API integration (uncomment when backend is ready)
      // const response = await api.post<LoginResponse>('/api/v1/auth/login', credentials);
      // if (response.data?.success) {
      //   const { user: userData, tokens } = response.data;
      //   setUser(userData);
      //   localStorage.setItem('authToken', tokens.accessToken);
      //   if (tokens.refreshToken) {
      //     localStorage.setItem('refreshToken', tokens.refreshToken);
      //   }
      // }
      
      throw new Error('Invalid credentials');
    } catch (error) {
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = (): void => {
    setUser(null);
    localStorage.removeItem('authToken');
    localStorage.removeItem('refreshToken');
  };

  const refreshToken = async (): Promise<void> => {
    try {
      const refreshToken = localStorage.getItem('refreshToken');
      if (!refreshToken) {
        logout();
        return;
      }

      // For real API integration (uncomment when backend is ready)
      // const response = await api.post<AuthTokens>('/api/v1/auth/refresh', {
      //   refreshToken
      // });
      // 
      // if (response.data?.success) {
      //   localStorage.setItem('authToken', response.data.accessToken);
      //   if (response.data.refreshToken) {
      //     localStorage.setItem('refreshToken', response.data.refreshToken);
      //   }
      // } else {
      //   logout();
      // }
    } catch (error) {
      console.error('Token refresh failed:', error);
      logout();
    }
  };

  // Check for existing session on mount
  useEffect(() => {
    const checkAuth = async () => {
      try {
        const token = localStorage.getItem('authToken');
        if (token) {
          // Mock user restoration for development
          if (token === 'mock-token-user') {
            setUser({
              id: '1',
              email: 'demo@firm.com',
              name: 'Demo User',
              role: 'user',
              createdAt: new Date().toISOString(),
              updatedAt: new Date().toISOString()
            });
          } else if (token === 'mock-token-admin') {
            setUser({
              id: '2',
              email: 'admin@firm.com',
              name: 'Admin User',
              role: 'admin',
              createdAt: new Date().toISOString(),
              updatedAt: new Date().toISOString()
            });
          }
          
          // For real API integration (uncomment when backend is ready)
          // const response = await api.get<User>('/api/v1/auth/me');
          // if (response.data?.success) {
          //   setUser(response.data.user);
          // } else {
          //   logout();
          // }
        }
      } catch (error) {
        console.error('Auth check failed:', error);
        logout();
      } finally {
        setIsLoading(false);
      }
    };

    checkAuth();
  }, []);

  const value: AuthContextType = {
    user,
    isAuthenticated,
    isLoading,
    login,
    logout,
    refreshToken,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);
  if (context === undefined) throw new Error('useAuth must be used within an AuthProvider');
  return context;
}
