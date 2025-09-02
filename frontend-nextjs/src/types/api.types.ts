export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
  pagination?: {
    page: number;
    limit: number;
    total: number;
    totalPages: number;
  };
}

export interface ApiError {
  message: string;
  code: string;
  details?: any;
  statusCode: number;
}

export interface PaginationParams {
  page?: number;
  limit?: number;
  sortBy?: string;
  sortOrder?: 'asc' | 'desc';
}

export interface SearchParams extends PaginationParams {
  query?: string;
  filters?: Record<string, any>;
}

export interface AnalyticsData {
  totalUsers: number;
  totalDocuments: number;
  totalQueries: number;
  avgResponseTime: number;
  usageToday: number;
  usageThisWeek: number;
  usageThisMonth: number;
  topQueries: Array<{
    query: string;
    count: number;
  }>;
  documentTypes: Array<{
    type: string;
    count: number;
  }>;
  responseTimeHistory: Array<{
    date: string;
    avgTime: number;
  }>;
  usageHistory: Array<{
    date: string;
    queries: number;
    documents: number;
  }>;
}

export interface SystemSettings {
  maxFileSize: number;
  allowedFileTypes: string[];
  maxDocuments: number;
  voiceEnabled: boolean;
  defaultVoice: string;
  responseTimeout: number;
  maintenanceMode: boolean;
}
