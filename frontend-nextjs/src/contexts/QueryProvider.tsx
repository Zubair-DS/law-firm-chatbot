'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import dynamic from 'next/dynamic';
import { useState } from 'react';

interface QueryProviderProps {
  children: React.ReactNode;
}

// Dynamically load React Query Devtools only in development and on the client.
// This avoids build/runtime errors when the devtools package isn't present in production installs.
const Devtools = process.env.NODE_ENV === 'development'
  ? (dynamic(
      () => import('@tanstack/react-query-devtools').then(m => m.ReactQueryDevtools as any),
      { ssr: false }
    ) as any)
  : (() => null as any);

export function QueryProvider({ children }: QueryProviderProps) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000, // 1 minute
            retry: (failureCount, error: any) => {
              // Don't retry on 401 or 403 errors
              if (error?.response?.status === 401 || error?.response?.status === 403) {
                return false;
              }
              return failureCount < 3;
            },
          },
          mutations: {
            retry: false,
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>
      {children}
  {process.env.NODE_ENV === 'development' && <Devtools initialIsOpen={false} />}
    </QueryClientProvider>
  );
}
