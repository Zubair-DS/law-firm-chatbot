'use client';

import { Message } from '@/types/chat.types';
import { formatDateTime } from '@/lib/utils';

interface MessageBubbleProps {
  message: Message;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';
  
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className="flex items-start space-x-3 max-w-xs lg:max-w-md">
        {!isUser && (
          <div className="w-8 h-8 bg-legal-secondary rounded-full flex items-center justify-center flex-shrink-0">
            <span className="text-white text-xs font-medium">AI</span>
          </div>
        )}
        
        <div className="flex flex-col">
          <div className={isUser ? 'message-user' : 'message-assistant'}>
            <p className="legal-body-sm whitespace-pre-wrap">
              {message.content}
            </p>
            
            {message.metadata?.audioUrl && (
              <div className="mt-2">
                <audio
                  controls
                  className="w-full max-w-xs"
                  src={message.metadata.audioUrl}
                >
                  Your browser does not support the audio element.
                </audio>
              </div>
            )}
          </div>
          
          <div className={`mt-1 ${isUser ? 'text-right' : 'text-left'}`}>
            <span className="legal-caption-sm text-gray-500">
              {formatDateTime(message.timestamp)}
              {message.type === 'voice' && (
                <span className="ml-1" title="Voice message">
                  🎤
                </span>
              )}
            </span>
          </div>
        </div>
        
        {isUser && (
          <div className="w-8 h-8 bg-legal-primary rounded-full flex items-center justify-center flex-shrink-0">
            <span className="text-white text-xs font-medium">You</span>
          </div>
        )}
      </div>
    </div>
  );
}
