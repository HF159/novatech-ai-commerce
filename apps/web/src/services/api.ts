import axios from 'axios';

// Global logout callback - will be set by the app
let globalLogoutCallback: (() => void) | null = null;

export const setGlobalLogoutCallback = (callback: () => void) => {
  globalLogoutCallback = callback;
};

// Laravel backend URL - matches Laravel default configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
  withCredentials: true, // Enable for Laravel Sanctum CSRF protection
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    // Add CSRF token for Laravel Sanctum
    const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');
    if (csrfToken) {
      config.headers['X-CSRF-TOKEN'] = csrfToken;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Log API errors for debugging
    console.error('API Error:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      data: error.response?.data,
      message: error.message
    });

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      // Laravel Sanctum doesn't use refresh tokens by default
      // If token is invalid, clear storage and redirect to login
      localStorage.removeItem('token');
      localStorage.removeItem('userEmail');
      
      // Only handle logout if not already on login page and not a network error
      if (window.location.pathname !== '/login' && !error.message?.includes('Network Error')) {
        console.log('401 error detected, triggering logout');
        // Use callback to trigger Redux logout action (no page refresh)
        if (globalLogoutCallback) {
          globalLogoutCallback();
        }
      }
    }

    return Promise.reject(error);
  }
);

export default api;