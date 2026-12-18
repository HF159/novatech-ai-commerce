import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import type { PayloadAction } from '@reduxjs/toolkit';
import type { User, LoginRequest, RegisterRequest } from '../../types';
import { authService } from '../../services/authService';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

// Helper function to get initial auth state
const getInitialAuthState = (): AuthState => {
  const token = localStorage.getItem('token');
  const userStr = localStorage.getItem('user');
  let user: User | null = null;
  
  try {
    user = userStr ? JSON.parse(userStr) : null;
  } catch (error) {
    console.warn('Failed to parse stored user data');
    localStorage.removeItem('user');
  }
  
  return {
    user,
    token,
    isAuthenticated: !!(token && user), // Set true if both token and user exist
    isLoading: false,
    error: null,
  };
};

const initialState: AuthState = getInitialAuthState();

export const login = createAsyncThunk(
  'auth/login',
  async (credentials: LoginRequest, { rejectWithValue }) => {
    try {
      const response = await authService.login(credentials);
      localStorage.setItem('token', response.token);
      localStorage.setItem('user', JSON.stringify(response.user));
      return response;
    } catch (error: any) {
      // Handle different types of login errors
      let errorMessage = 'Login failed';
      
      if (error.status === 401) {
        errorMessage = 'Invalid email or password. Please check your credentials and try again.';
      } else if (error.status === 422) {
        // Handle validation errors
        const errors = error.errors || {};
        if (errors.email) {
          errorMessage = errors.email[0];
        } else if (errors.password) {
          errorMessage = errors.password[0];
        } else {
          errorMessage = error.message || 'Invalid login credentials';
        }
      } else if (error.status === 429) {
        errorMessage = 'Too many login attempts. Please try again later.';
      } else if (error.status >= 500) {
        errorMessage = 'Server error. Please try again later.';
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      return rejectWithValue(errorMessage);
    }
  }
);

export const register = createAsyncThunk(
  'auth/register',
  async (userData: RegisterRequest, { rejectWithValue }) => {
    try {
      const response = await authService.register(userData);
      localStorage.setItem('token', response.token);
      localStorage.setItem('user', JSON.stringify(response.user));
      return response;
    } catch (error: any) {
      // Handle different types of registration errors
      let errorMessage = 'Registration failed';
      
      if (error.status === 422) {
        // Handle validation errors
        const errors = error.errors || {};
        if (errors.email) {
          errorMessage = errors.email[0];
        } else if (errors.password) {
          errorMessage = errors.password[0];
        } else if (errors.name) {
          errorMessage = errors.name[0];
        } else if (errors.phone) {
          errorMessage = errors.phone[0];
        } else {
          // Get first validation error
          const firstError = Object.values(errors)[0];
          errorMessage = Array.isArray(firstError) ? firstError[0] : (firstError as string);
        }
      } else if (error.status === 409) {
        errorMessage = 'An account with this email already exists. Please use a different email or try logging in.';
      } else if (error.status === 429) {
        errorMessage = 'Too many registration attempts. Please try again later.';
      } else if (error.status >= 500) {
        errorMessage = 'Server error. Please try again later.';
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      return rejectWithValue(errorMessage);
    }
  }
);

export const logout = createAsyncThunk(
  'auth/logout',
  async (_, { rejectWithValue }) => {
    try {
      await authService.logout();
      localStorage.removeItem('token');
      localStorage.removeItem('user');
    } catch (error: any) {
      // Always clear local storage even if API call fails
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      return rejectWithValue(error.response?.data?.message || 'Logout failed');
    }
  }
);

export const getCurrentUser = createAsyncThunk(
  'auth/getCurrentUser',
  async (_, { rejectWithValue }) => {
    try {
      const user = await authService.getCurrentUser();
      localStorage.setItem('user', JSON.stringify(user));
      return user;
    } catch (error: any) {
      console.log('🔍 getCurrentUser failed:', error.message);
      
      // Only clear auth state for actual authentication errors, not network errors
      const isNetworkError = error.message?.includes('Network Error') || error.code === 'ECONNREFUSED';
      const isServerDown = error.response?.status >= 500 || !error.response;
      
      if (!isNetworkError && !isServerDown && error.response?.status === 401) {
        // Only clear localStorage for real auth failures (401 from server)
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        return rejectWithValue({ clearAuth: true, message: error.response?.data?.message || 'Authentication failed' });
      } else {
        // Don't clear auth state for network/server issues
        return rejectWithValue({ clearAuth: false, message: 'Network error - keeping current session' });
      }
    }
  }
);

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setUser: (state, action: PayloadAction<User>) => {
      state.user = action.payload;
      state.isAuthenticated = true;
      localStorage.setItem('user', JSON.stringify(action.payload));
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(login.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(login.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload.user;
        state.token = action.payload.token;
        state.isAuthenticated = true;
        state.error = null;
      })
      .addCase(login.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
        state.isAuthenticated = false;
      })
      .addCase(register.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(register.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload.user;
        state.token = action.payload.token;
        state.isAuthenticated = true;
        state.error = null;
      })
      .addCase(register.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
        state.isAuthenticated = false;
      })
      .addCase(logout.fulfilled, (state) => {
        state.user = null;
        state.token = null;
        state.isAuthenticated = false;
        state.error = null;
      })
      .addCase(logout.rejected, (state) => {
        // Clear state even if logout API call fails
        state.user = null;
        state.token = null;
        state.isAuthenticated = false;
        state.error = null;
      })
      .addCase(getCurrentUser.fulfilled, (state, action) => {
        state.user = action.payload;
        state.isAuthenticated = true;
      })
      .addCase(getCurrentUser.rejected, (state, action) => {
        const payload = action.payload as any;
        
        if (payload?.clearAuth) {
          console.log('🚨 getCurrentUser.rejected - CLEARING AUTH STATE (real auth failure) at', new Date().toLocaleTimeString());
          state.user = null;
          state.token = null;
          state.isAuthenticated = false;
          // localStorage already cleared in thunk
        } else {
          console.log('🔍 getCurrentUser.rejected - KEEPING AUTH STATE (network error) at', new Date().toLocaleTimeString());
          // Keep current auth state for network errors
        }
      });
  },
});

export const { clearError, setUser } = authSlice.actions;
export default authSlice.reducer;