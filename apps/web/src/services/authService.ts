import { api } from './api';
import type { User, LoginRequest, RegisterRequest, AuthResponse } from '../types';
import { getUserByEmail } from '../data/dummyData';

// Use dummy data for development
const USE_DUMMY_DATA = true;

class AuthService {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    if (USE_DUMMY_DATA) {
      return this.mockLogin(credentials);
    }
    
    try {
      const response = await api.post('/auth/login', credentials);
      return response.data;
    } catch (error) {
      // Fallback to mock data for development
      return this.mockLogin(credentials);
    }
  }

  async register(userData: RegisterRequest): Promise<AuthResponse> {
    if (USE_DUMMY_DATA) {
      return this.mockRegister(userData);
    }
    
    try {
      const response = await api.post('/auth/register', userData);
      return response.data;
    } catch (error) {
      // Fallback to mock registration
      return this.mockRegister(userData);
    }
  }

  async logout(): Promise<void> {
    if (USE_DUMMY_DATA) {
      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 200));
      return;
    }
    
    try {
      await api.post('/auth/logout');
    } catch (error) {
      // Always clear local storage even if API call fails
      console.warn('Logout API call failed, clearing local storage');
    }
  }

  async getCurrentUser(): Promise<User> {
    if (USE_DUMMY_DATA) {
      await new Promise(resolve => setTimeout(resolve, 300));
      const token = localStorage.getItem('token');
      const userEmail = localStorage.getItem('userEmail');
      
      if (!token || !userEmail) {
        throw new Error('No valid session found');
      }
      
      const user = getUserByEmail(userEmail);
      if (!user) {
        throw new Error('User not found');
      }
      
      return user as any;
    }
    
    try {
      const response = await api.get('/auth/me');
      return response.data;
    } catch (error) {
      throw new Error('Failed to get current user');
    }
  }

  async refreshToken(): Promise<string> {
    const refreshToken = localStorage.getItem('refreshToken');
    if (!refreshToken) {
      throw new Error('No refresh token available');
    }

    const response = await api.post('/auth/refresh', { refreshToken });
    return response.data.token;
  }

  async forgotPassword(email: string): Promise<void> {
    await api.post('/auth/forgot-password', { email });
  }

  async resetPassword(token: string, password: string): Promise<void> {
    await api.post('/auth/reset-password', { token, password });
  }

  async changePassword(currentPassword: string, newPassword: string): Promise<void> {
    await api.put('/auth/change-password', { currentPassword, newPassword });
  }

  // Mock methods for development
  private async mockLogin(credentials: LoginRequest): Promise<AuthResponse> {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 1000));

    const user = getUserByEmail(credentials.email);
    if (!user || credentials.password !== 'password') {
      throw new Error('Invalid email or password');
    }

    // Store email for getCurrentUser
    localStorage.setItem('userEmail', credentials.email);

    return {
      user: user as any,
      token: 'mock-jwt-token-' + Date.now(),
      refreshToken: 'mock-refresh-token-' + Date.now(),
      expiresIn: 3600,
    };
  }

  private async mockRegister(userData: RegisterRequest): Promise<AuthResponse> {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 1000));

    const newUser: User = {
      id: Date.now().toString(),
      email: userData.email,
      username: userData.username,
      firstName: userData.firstName,
      lastName: userData.lastName,
      roles: [{ id: '2', name: 'customer', permissions: ['read:products', 'write:orders'] }],
      permissions: ['read:products', 'write:orders'],
      isActive: true,
      isVerified: false,
      membershipLevel: 'bronze',
      addresses: [],
      preferences: {
        theme: 'light',
        language: 'en',
        currency: 'USD',
        notifications: {
          email: true,
          sms: false,
          push: true,
          marketing: false,
        },
        privacy: {
          profileVisibility: 'public',
          showOnlineStatus: true,
          allowDirectMessages: true,
        },
      },
      createdAt: new Date(),
      updatedAt: new Date(),
      twoFactorEnabled: false,
    };

    return {
      user: newUser,
      token: 'mock-jwt-token',
      refreshToken: 'mock-refresh-token',
      expiresIn: 3600,
    };
  }
}

export const authService = new AuthService();