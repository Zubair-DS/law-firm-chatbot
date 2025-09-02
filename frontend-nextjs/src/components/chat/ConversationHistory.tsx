'use client';

import { useState, useEffect } from 'react';
import { ChatSession } from '@/types/chat.types';
import { formatDate } from '@/lib/utils';

interface ConversationHistoryProps {
  onSelectSession: (session: ChatSession) => void;
  currentSessionId?: string;
}

export function ConversationHistory({ 
  onSelectSession, 
  currentSessionId 
}: ConversationHistoryProps) {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    setIsLoading(true);
    try {
      // Simulate API call - replace with actual API integration
      const mockSessions: ChatSession[] = [
        {
          id: '1',
          title: 'Contract Review Discussion',
          messages: [],
          createdAt: new Date(Date.now() - 86400000).toISOString(), // 1 day ago
          updatedAt: new Date(Date.now() - 86400000).toISOString(),
          userId: 'user1',
        },
        {
          id: '2',
          title: 'Employment Law Query',
          messages: [],
          createdAt: new Date(Date.now() - 172800000).toISOString(), // 2 days ago
          updatedAt: new Date(Date.now() - 172800000).toISOString(),
          userId: 'user1',
        },
        {
          id: '3',
          title: 'Intellectual Property Research',
          messages: [],
          createdAt: new Date(Date.now() - 259200000).toISOString(), // 3 days ago
          updatedAt: new Date(Date.now() - 259200000).toISOString(),
          userId: 'user1',
        },
      ];
      
      setTimeout(() => {
        setSessions(mockSessions);
        setIsLoading(false);
      }, 500);
    } catch (error) {
      console.error('Error loading sessions:', error);
      setIsLoading(false);
    }
  };

  const handleNewSession = () => {
    const newSession: ChatSession = {
      id: Date.now().toString(),
      title: 'New Conversation',
      messages: [],
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      userId: 'user1',
    };
    
    setSessions(prev => [newSession, ...prev]);
    onSelectSession(newSession);
  };

  if (isLoading) {
    return (
      <div className="p-4">
        <div className="animate-pulse space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-12 bg-gray-200 rounded-lg"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      <div className="p-4 border-b border-gray-200">
        <button
          onClick={handleNewSession}
          className="w-full btn-legal-primary text-sm py-2"
        >
          + New Conversation
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {sessions.length === 0 ? (
          <div className="text-center py-8">
            <p className="legal-caption text-gray-500">
              No conversations yet
            </p>
          </div>
        ) : (
          sessions.map((session) => (
            <button
              key={session.id}
              onClick={() => onSelectSession(session)}
              className={`w-full text-left p-3 rounded-lg transition-colors ${
                session.id === currentSessionId
                  ? 'bg-legal-primary text-white'
                  : 'hover:bg-gray-100'
              }`}
            >
              <div className="legal-body-sm font-medium truncate">
                {session.title}
              </div>
              <div className={`legal-caption-sm mt-1 ${
                session.id === currentSessionId
                  ? 'text-blue-100'
                  : 'text-gray-500'
              }`}>
                {formatDate(session.updatedAt)}
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  );
}
