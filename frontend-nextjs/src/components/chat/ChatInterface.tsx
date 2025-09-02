'use client';

import { useState, useEffect, useRef } from 'react';
import { User } from '@/types/auth.types';
import { Message, ChatSession } from '@/types/chat.types';
import { ChatHeader } from './ChatHeader';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { VoiceControls } from '@/components/voice/VoiceControls';
import { ConversationHistory } from './ConversationHistory';

interface ChatInterfaceProps {
  user: User;
}

export function ChatInterface({ user }: ChatInterfaceProps) {
  const [currentSession, setCurrentSession] = useState<ChatSession | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [isMobile, setIsMobile] = useState(false);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const checkMobile = () => {
      setIsMobile(window.innerWidth < 768);
    };
    
    checkMobile();
    window.addEventListener('resize', checkMobile);
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async (content: string) => {
    if (!content.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: content.trim(),
      role: 'user',
      timestamp: new Date().toISOString(),
      type: 'text',
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Simulate API call - replace with actual API integration
      setTimeout(() => {
        const assistantMessage: Message = {
          id: (Date.now() + 1).toString(),
          content: `Thank you for your question: "${content}". I'm here to help with your legal research. This is a simulated response - the actual AI integration will provide comprehensive legal insights based on your firm's document repository.`,
          role: 'assistant',
          timestamp: new Date().toISOString(),
          type: 'text',
        };

        setMessages(prev => [...prev, assistantMessage]);
        setIsLoading(false);
      }, 1500);
    } catch (error) {
      console.error('Error sending message:', error);
      setIsLoading(false);
    }
  };

  const handleVoiceMessage = async (transcript: string) => {
    if (transcript.trim()) {
      await handleSendMessage(transcript);
    }
  };

  const layoutClasses = isMobile 
    ? 'chat-mobile' 
    : 'chat-desktop';

  return (
    <div className={`${layoutClasses} relative`}>
      {/* Header */}
      <ChatHeader 
        user={user}
        currentSession={currentSession}
        onToggleHistory={() => setShowHistory(!showHistory)}
        showHistoryButton={!isMobile}
      />

      {/* Main Chat Area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Conversation History - Desktop Only */}
        {!isMobile && showHistory && (
          <div className="w-80 border-r border-gray-200 bg-legal-bg-secondary">
            <ConversationHistory 
              onSelectSession={setCurrentSession}
              currentSessionId={currentSession?.id}
            />
          </div>
        )}

        {/* Chat Messages */}
        <div className="flex-1 flex flex-col overflow-hidden">
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 ? (
              <div className="flex-1 flex items-center justify-center">
                <div className="text-center max-w-md">
                  <div className="w-16 h-16 mx-auto mb-4 bg-legal-primary rounded-full flex items-center justify-center">
                    <span className="text-2xl text-white">⚖️</span>
                  </div>
                  <h3 className="legal-heading-md mb-2">
                    Welcome to your AI Legal Assistant
                  </h3>
                  <p className="legal-caption">
                    Ask questions about your cases, research legal precedents, 
                    or get insights from your document repository. 
                    You can type your question or use voice input.
                  </p>
                </div>
              </div>
            ) : (
              <MessageList 
                messages={messages}
                isLoading={isLoading}
              />
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Chat Input */}
          <div className="border-t border-gray-200 bg-white p-4">
            <div className="max-w-4xl mx-auto">
              <div className="flex items-end space-x-4">
                <div className="flex-1">
                  <ChatInput
                    onSendMessage={handleSendMessage}
                    disabled={isLoading}
                    placeholder="Ask a legal question or describe your case..."
                  />
                </div>
                <VoiceControls
                  onVoiceMessage={handleVoiceMessage}
                  disabled={isLoading}
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Mobile History Modal */}
      {isMobile && showHistory && (
        <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex">
          <div className="w-80 bg-white ml-auto">
            <div className="flex items-center justify-between p-4 border-b">
              <h2 className="legal-heading-sm">Conversation History</h2>
              <button
                onClick={() => setShowHistory(false)}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                ✕
              </button>
            </div>
            <ConversationHistory 
              onSelectSession={(session: ChatSession) => {
                setCurrentSession(session);
                setShowHistory(false);
              }}
              currentSessionId={currentSession?.id}
            />
          </div>
        </div>
      )}
    </div>
  );
}
