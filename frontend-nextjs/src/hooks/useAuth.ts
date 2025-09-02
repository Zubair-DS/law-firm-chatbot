// Canonical auth implementation lives in contexts/AuthContext.
// This file simply re-exports for ergonomic imports ("@/hooks/useAuth").
export { AuthProvider, useAuth } from '@/contexts/AuthContext';
