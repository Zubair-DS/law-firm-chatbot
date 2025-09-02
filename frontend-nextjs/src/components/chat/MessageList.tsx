'use client';

import { Message } from '@/types/chat.types';
import { MessageBubble } from './MessageBubble';
import { LoadingSpinner } from '@/components/shared/LoadingSpinner';

interface MessageListProps {
  messages: Message[];
  isLoading?: boolean;
}

export function MessageList({ messages, isLoading = false }: MessageListProps) {
  return (
    <div className="space-y-4">
      {messages.map((message) => (
        <MessageBubble key={message.id} message={message} />
      ))}
      
      {isLoading && (
        <div className="flex items-start space-x-3">
          <div className="w-8 h-8 bg-legal-secondary rounded-full flex items-center justify-center flex-shrink-0">
            <span className="text-white text-xs">AI</span>
          </div>
          <div className="message-assistant flex items-center space-x-2">
            <LoadingSpinner size="small" />
            <span className="legal-caption">Thinking...</span>
          </div>
        </div>
      )}
    </div>
  );
}
