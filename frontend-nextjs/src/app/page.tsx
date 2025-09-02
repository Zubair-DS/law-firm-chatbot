'use client';

import { useState, useEffect } from 'react';
import { useAuth } from '@/hooks/useAuth';
import { ChatInterface } from '@/components/chat/ChatInterface';
import { LoginForm } from '@/components/auth/LoginForm';
import { LoadingSpinner } from '@/components/shared/LoadingSpinner';

export default function ChatPage() {
  const { isAuthenticated, isLoading, user } = useAuth();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted || isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-legal-bg-secondary">
        <LoadingSpinner size="large" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center login-gradient-bg px-4 py-12">
        <div className="w-full max-w-md animate-fade-in-up">
          <div className="text-center mb-8">
            <h1 className="legal-heading-lg mb-2">
              Law Firm AI Assistant
            </h1>
            <div className="legal-accent-bar" />
            <p className="legal-caption">
              Professional AI-powered legal research and consultation
            </p>
          </div>
          <LoginForm />
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen overflow-hidden bg-legal-bg-primary">
      <ChatInterface user={user!} />
    </div>
  );
}
