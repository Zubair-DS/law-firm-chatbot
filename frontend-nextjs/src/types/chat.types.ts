export interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: string;
  type: 'text' | 'voice';
  metadata?: {
    audioUrl?: string;
    duration?: number;
    confidence?: number;
  };
}

export interface ChatSession {
  id: string;
  title: string;
  messages: Message[];
  createdAt: string;
  updatedAt: string;
  userId: string;
}

export interface ChatRequest {
  message: string;
  sessionId?: string;
  context?: Record<string, any>;
}

export interface ChatResponse {
  message: string;
  sessionId: string;
  metadata?: {
    sources?: string[];
    confidence?: number;
    responseTime?: number;
  };
}

export interface VoiceRequest {
  audioData: Blob;
  sessionId?: string;
}

export interface VoiceResponse {
  transcript: string;
  response: string;
  audioUrl?: string;
  sessionId: string;
}
