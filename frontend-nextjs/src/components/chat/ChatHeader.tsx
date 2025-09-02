'use client';

import { User } from '@/types/auth.types';
import { useAuth } from '@/hooks/useAuth';
import { ChatSession } from '@/types/chat.types';

interface ChatHeaderProps {
  user: User;
  currentSession: ChatSession | null;
  onToggleHistory: () => void;
  showHistoryButton: boolean;
}

export function ChatHeader({ 
  user, 
  currentSession, 
  onToggleHistory, 
  showHistoryButton 
}: ChatHeaderProps) {
  const { logout } = useAuth();
  return (
    <div className="border-b border-gray-200 bg-white px-4 py-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-legal-primary rounded-full flex items-center justify-center">
              <span className="text-white text-sm font-medium">
                {user.name.charAt(0).toUpperCase()}
              </span>
            </div>
            <div>
              <h1 className="legal-heading-sm">
                AI Legal Assistant
              </h1>
              {currentSession && (
                <p className="legal-caption-sm">
                  {currentSession.title}
                </p>
              )}
            </div>
          </div>
        </div>

  <div className="flex items-center space-x-3">
          {showHistoryButton && (
            <button
              onClick={onToggleHistory}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              title="Toggle conversation history"
            >
              <svg
                className="w-5 h-5 text-gray-600"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
            </button>
          )}

          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="legal-caption-sm text-gray-600">
                Connected
              </span>
            </div>
            <button
              onClick={logout}
              className="btn-ghost text-xs"
              title="Sign out"
            >
              Sign Out
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
