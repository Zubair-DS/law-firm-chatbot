export interface Document {
  id: string;
  filename: string;
  originalName: string;
  size: number;
  mimeType: string;
  uploadedAt: string;
  processedAt?: string;
  status: 'uploading' | 'processing' | 'completed' | 'failed';
  userId: string;
  metadata?: {
    pages?: number;
    wordCount?: number;
    language?: string;
    extractedText?: string;
  };
  error?: string;
}

export interface DocumentUploadRequest {
  file: File;
  metadata?: Record<string, any>;
}

export interface DocumentUploadResponse {
  document: Document;
  uploadUrl?: string;
}

export interface DocumentStats {
  totalDocuments: number;
  totalSize: number;
  processingCount: number;
  completedCount: number;
  failedCount: number;
  avgProcessingTime: number;
}

export interface UploadProgress {
  documentId: string;
  progress: number;
  status: string;
}
