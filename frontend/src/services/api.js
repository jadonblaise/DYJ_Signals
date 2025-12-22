// frontend/src/services/api.js

import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Don't redirect on network errors or when there's no response
    if (!error.response) {
      // Network error - don't redirect, just reject
      return Promise.reject(error);
    }

    // If error is 401 and we haven't retried yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (!refreshToken) {
          // No refresh token, clear auth and only redirect if not on public page
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          const isPublicPage = ['/', '/login', '/register', '/pricing', '/blog', '/about', '/contact'].includes(window.location.pathname);
          if (!isPublicPage) {
            window.location.href = '/login';
          }
          throw new Error('No refresh token');
        }

        // Try to refresh the token
        const response = await axios.post(`${API_URL}/token/refresh/`, {
          refresh: refreshToken,
        });

        const { access, refresh } = response.data;
        localStorage.setItem('access_token', access);
        if (refresh) {
          localStorage.setItem('refresh_token', refresh);
        }

        // Retry original request with new token
        originalRequest.headers.Authorization = `Bearer ${access}`;
        return api(originalRequest);
      } catch (refreshError) {
        // Refresh failed, logout user but only redirect if not on public page
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        const isPublicPage = ['/', '/login', '/register', '/pricing', '/blog', '/about', '/contact'].includes(window.location.pathname);
        if (!isPublicPage && !originalRequest.url?.includes('/auth/profile/')) {
          window.location.href = '/login';
        }
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default api;