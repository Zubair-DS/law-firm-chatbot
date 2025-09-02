// Unified auth hook: switches between mock AuthContext and Azure B2C based on env flag
// Deprecated unified auth hook; always use mock auth now.
import { useAuth as useMockAuth } from '@/contexts/AuthContext';
export function useUnifiedAuth() { return useMockAuth(); }
