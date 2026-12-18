import { api } from './api';
import type { User, LoginRequest, RegisterRequest, AuthResponse, ApiError } from '../types';

class AuthService {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    try {
      const response = await api.post('/auth/login', {
        email: credentials.email,
        password: credentials.password,
      });
      
      // Transform Laravel user data to match React User interface
      const laravelUser = response.data.user;
      const transformedUser = {
        id: laravelUser.id.toString(),
        email: laravelUser.email,
        username: laravelUser.email, // Laravel doesn't have username, use email
        firstName: laravelUser.name?.split(' ')[0] || 'User',
        lastName: laravelUser.name?.split(' ').slice(1).join(' ') || '',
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

      return {
        user: transformedUser,
        token: response.data.token,
        refreshToken: '', // Laravel Sanctum doesn't use refresh tokens by default
        expiresIn: 3600, // Default expiration
      };
    } catch (error: unknown) {
      const errorResponse = (error as any)?.response;
      const apiError: ApiError = {
        message: errorResponse?.data?.message || 'Login failed',
        status: errorResponse?.status || 500,
        errors: errorResponse?.data?.errors || {}
      };
      
      // Provide more specific error messages
      if (apiError.status === 401) {
        apiError.message = 'Invalid email or password. Please check your credentials and try again.';
      } else if (apiError.status === 422) {
        const errors = apiError.errors || {};
        if (errors.email) {
          apiError.message = errors.email[0];
        } else if (errors.password) {
          apiError.message = errors.password[0];
        }
      }
      
      console.error('Login failed:', apiError);
      throw apiError;
    }
  }

  async register(userData: RegisterRequest): Promise<AuthResponse> {
    // Send phone number as-is without cleaning or validation
    const cleanedPhone = userData.phone || '';
    
    try {
      const response = await api.post('/auth/register', {
        name: `${userData.firstName} ${userData.lastName}`,
        email: userData.email,
        password: userData.password,
        password_confirmation: userData.confirmPassword,
        phone: cleanedPhone,
      });
      
      // Transform Laravel user data to match React User interface
      const laravelUser = response.data.user;
      const transformedUser = {
        id: laravelUser.id.toString(),
        email: laravelUser.email,
        username: laravelUser.email, // Laravel doesn't have username, use email
        firstName: laravelUser.name?.split(' ')[0] || 'User',
        lastName: laravelUser.name?.split(' ').slice(1).join(' ') || '',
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

      return {
        user: transformedUser,
        token: response.data.token,
        refreshToken: '',
        expiresIn: 3600,
      };
    } catch (error: unknown) {
      const errorResponse = (error as any)?.response;
      const apiError: ApiError = {
        message: errorResponse?.data?.message || 'Registration failed',
        status: errorResponse?.status || 500,
        errors: errorResponse?.data?.errors || {}
      };
      
      // Provide more specific error messages
      if (apiError.status === 422) {
        const errors = apiError.errors || {};
        if (errors.email) {
          apiError.message = errors.email[0];
        } else if (errors.password) {
          apiError.message = errors.password[0];
        } else if (errors.name) {
          apiError.message = errors.name[0];
        } else if (errors.phone) {
          apiError.message = errors.phone[0];
        } else {
          // Get first validation error
          const firstError = Object.values(errors)[0];
          apiError.message = Array.isArray(firstError) ? firstError[0] : (firstError as string);
        }
      } else if (apiError.status === 409) {
        apiError.message = 'An account with this email already exists. Please use a different email or try logging in.';
      }
      
      console.error('Registration failed:', apiError);
      console.error('Full error response:', errorResponse?.data);
      console.error('Specific validation errors:', errorResponse?.data?.errors);
      console.error('Request data sent:', {
        name: `${userData.firstName} ${userData.lastName}`,
        email: userData.email,
        password: userData.password,
        password_confirmation: userData.confirmPassword,
        phone: cleanedPhone,
      });
      throw apiError;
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
        firstName: laravelUser.name?.split(' ')[0] || 'User',
        lastName: laravelUser.name?.split(' ').slice(1).join(' ') || '',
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
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to get current user',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Failed to get current user:', apiError);
      throw apiError;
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
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Forgot password failed',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Forgot password failed:', apiError);
      throw apiError;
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
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Password reset failed',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Password reset failed:', apiError);
      throw apiError;
    }
  }

  async changePassword(passwordData: {
    currentPassword: string;
    newPassword: string;
  }): Promise<void> {
    try {
      await api.put('/auth/password', { 
        current_password: passwordData.currentPassword, 
        password: passwordData.newPassword,
        password_confirmation: passwordData.newPassword
      });
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Password change failed',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Password change failed:', apiError);
      throw apiError;
    }
  }

  async updateProfile(profileData: {
    firstName: string;
    lastName: string;
    phone?: string;
    dateOfBirth?: string;
    gender?: string;
  }): Promise<User> {
    try {
      const response = await api.put('/auth/profile', {
        name: `${profileData.firstName} ${profileData.lastName}`,
        phone: profileData.phone,
        date_of_birth: profileData.dateOfBirth,
        gender: profileData.gender
      });
      return response.data;
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Profile update failed',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Profile update failed:', apiError);
      throw apiError;
    }
  }

  // OTP-based methods for email verification and password reset
  async sendEmailVerificationOTP(email: string): Promise<void> {
    try {
      await api.post('/auth/send-email-verification-otp', { email });
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to send verification code',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      throw apiError;
    }
  }

  async verifyEmailOTP(email: string, otp: string): Promise<void> {
    try {
      console.log('Verifying email OTP:', { email, otp });
      const response = await api.post('/auth/verify-email-otp', { email, otp });
      console.log('OTP verification successful:', response.data);
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Invalid verification code',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('OTP verification failed:', apiError);
      console.error('Full OTP error response:', (error as any)?.response?.data);
      console.error('OTP data sent:', { email, otp });
      
      // Provide more specific error messages
      if (apiError.status === 422) {
        const errorData = (error as any)?.response?.data;
        if (errorData?.message?.includes('expired')) {
          apiError.message = 'Verification code has expired. Please request a new one.';
        } else if (errorData?.message?.includes('Invalid')) {
          apiError.message = 'Invalid verification code. Please check and try again.';
        } else {
          apiError.message = errorData?.message || 'Invalid verification code';
        }
      } else if (apiError.status === 500) {
        apiError.message = 'Server error. Your account may already be verified.';
      }
      
      throw apiError;
    }
  }

  async sendPasswordResetOTP(email: string): Promise<void> {
    try {
      await api.post('/auth/send-password-reset-otp', { email });
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to send password reset code',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      throw apiError;
    }
  }

  async verifyPasswordResetOTP(email: string, otp: string): Promise<void> {
    try {
      await api.post('/auth/verify-password-reset-otp', { email, otp });
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Invalid password reset code',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      throw apiError;
    }
  }

  async resetPasswordWithOTP(email: string, otp: string, newPassword: string): Promise<void> {
    try {
      await api.post('/auth/reset-password-with-otp', { 
        email, 
        otp, 
        password: newPassword,
        password_confirmation: newPassword
      });
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to reset password',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      throw apiError;
    }
  }
}

export const authService = new AuthService();