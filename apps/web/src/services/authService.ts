import { api } from './api';
import type { User, LoginRequest, RegisterRequest, AuthResponse } from '../types';

class AuthService {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    try {
      const response = await api.post('/auth/login', {
        email: credentials.email,
        password: credentials.password,
      });
      
      // Laravel returns the response structure from AuthController
      return {
        user: response.data.user,
        token: response.data.token,
        refreshToken: '', // Laravel Sanctum doesn't use refresh tokens by default
        expiresIn: 3600, // Default expiration
      };
    } catch (error: any) {
      console.error('Login failed:', error);
      throw error;
    }
  }

  async register(userData: RegisterRequest): Promise<AuthResponse> {
    try {
      const response = await api.post('/auth/register', {
        name: `${userData.firstName} ${userData.lastName}`,
        email: userData.email,
        password: userData.password,
        password_confirmation: userData.password,
        phone: userData.phone || '',
      });
      
      return {
        user: response.data.user,
        token: response.data.token,
        refreshToken: '',
        expiresIn: 3600,
      };
    } catch (error: any) {
      console.error('Registration failed:', error);
      throw error;
    }
  }

  async logout(): Promise<void> {
    try {
      await api.post('/auth/logout');
    } catch (error) {
      // Always clear local storage even if API call fails
      console.warn('Logout API call failed, clearing local storage');
    }
  }

  async getCurrentUser(): Promise<User> {
    try {
      const response = await api.get('/auth/user');
      // Transform Laravel user data to match React types
      const laravelUser = response.data.user;
      
      return {
        id: laravelUser.id.toString(),
        email: laravelUser.email,
        username: laravelUser.email, // Laravel doesn't have username, use email
        firstName: laravelUser.name.split(' ')[0] || '',
        lastName: laravelUser.name.split(' ').slice(1).join(' ') || '',
        phone: laravelUser.phone || '',
        roles: [{ 
          id: '1', 
          name: laravelUser.role, 
          permissions: laravelUser.role === 'admin' ? ['*'] : ['read:products', 'write:orders'] 
        }],
        permissions: laravelUser.role === 'admin' ? ['*'] : ['read:products', 'write:orders'],
        isActive: true,
        isVerified: !!laravelUser.email_verified_at,
        membershipLevel: 'bronze' as const,
        addresses: [],
        preferences: {
          theme: 'light' as const,
          language: 'en',
          currency: 'USD',
          notifications: {
            email: true,
            sms: false,
            push: true,
            marketing: false,
          },
          privacy: {
            profileVisibility: 'public' as const,
            showOnlineStatus: true,
            allowDirectMessages: true,
          },
        },
        createdAt: new Date(laravelUser.created_at),
        updatedAt: new Date(laravelUser.updated_at),
        twoFactorEnabled: false,
      };
    } catch (error: any) {
      console.error('Failed to get current user:', error);
      throw new Error('Failed to get current user');
    }
  }

  async refreshToken(): Promise<string> {
    // Laravel Sanctum doesn't use refresh tokens by default
    // Just return the current token or throw error
    const token = localStorage.getItem('token');
    if (!token) {
      throw new Error('No token available');
    }
    return token;
  }

  async forgotPassword(email: string): Promise<void> {
    try {
      await api.post('/auth/forgot-password', { email });
    } catch (error: any) {
      console.error('Forgot password failed:', error);
      throw error;
    }
  }

  async resetPassword(token: string, password: string, email: string): Promise<void> {
    try {
      await api.post('/auth/reset-password', { 
        token, 
        email,
        password, 
        password_confirmation: password 
      });
    } catch (error: any) {
      console.error('Password reset failed:', error);
      throw error;
    }
  }

  async changePassword(currentPassword: string, newPassword: string): Promise<void> {
    try {
      await api.put('/auth/password', { 
        current_password: currentPassword, 
        password: newPassword,
        password_confirmation: newPassword
      });
    } catch (error: any) {
      console.error('Password change failed:', error);
      throw error;
    }
  }
}

export const authService = new AuthService();