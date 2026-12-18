/**
 * Authentication Hook
 * 
 * Provides easy access to authentication state and methods
 * for use in the Nova AI Widget and other components
 */

import { useAppSelector } from '../store';

export interface AuthUser {
  id: string;
  email: string;
  username: string;
  firstName: string;
  lastName: string;
  name: string; // Computed property
  roles: any[];
  role: string; // Computed property
  created_at?: string;
  last_login?: string;
}

export interface AuthState {
  user: AuthUser | null;
  isAuthenticated: boolean;
  token: string | null;
  refreshToken: string | null;
  loading: boolean;
  error: string | null;
}

export const useAuth = (): AuthState => {
  const authState = useAppSelector((state) => state.auth);
  
  // Transform user to match AuthUser interface
  const user = authState.user ? {
    id: authState.user.id,
    email: authState.user.email,
    username: authState.user.username,
    firstName: authState.user.firstName,
    lastName: authState.user.lastName,
    name: `${authState.user.firstName} ${authState.user.lastName}`,
    roles: authState.user.roles,
    role: authState.user.roles?.[0]?.name || 'user',
    created_at: authState.user.createdAt?.toString(),
    last_login: authState.user.lastLoginAt?.toString()
  } : null;
  
  return {
    user,
    isAuthenticated: authState.isAuthenticated,
    token: authState.token,
    refreshToken: authState.token, // Using token as refreshToken fallback
    loading: authState.isLoading,
    error: authState.error
  };
};

export default useAuth;