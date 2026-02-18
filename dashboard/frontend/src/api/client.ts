/**
 * Axios API client for the dashboard backend
 */

import axios, { AxiosInstance } from 'axios';
import {
  SQLEvent,
  Recommendation,
  SummaryStats,
  TrendDataPoint,
  TopQuery,
  CausalGraphData
} from '../types';

// Create axios instance with base URL
const apiClient: AxiosInstance = axios.create({
  baseURL: '/api', // Will be proxied by nginx
  timeout: 10000,
});

// Request interceptor to add auth headers if needed
apiClient.interceptors.request.use(
  (config: any) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: any) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response: any) => {
    return response;
  },
  (error: any) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// API functions
const apiFunctions = {
  // Events endpoints
  getRecentEvents: async (
    limit = 50,
    eventType?: string,
    severity?: string,
    search?: string
  ): Promise<SQLEvent[]> => {
    const params = new URLSearchParams();
    params.append('limit', limit.toString());
    if (eventType) params.append('event_type', eventType);
    if (severity) params.append('severity', severity);
    if (search) params.append('search', search);
    
    const response = await apiClient.get(`/events?${params}`);
    return response.data;
  },

  getEventDetails: async (eventId: string): Promise<SQLEvent> => {
    const response = await apiClient.get(`/events/${eventId}`);
    return response.data;
  },

  getCausalChain: async (eventId: string): Promise<CausalGraphData> => {
    const response = await apiClient.get(`/events/${eventId}/causal-chain`);
    return response.data;
  },

  // Stats endpoints
  getSummaryStats: async (): Promise<SummaryStats> => {
    const response = await apiClient.get('/stats/summary');
    return response.data;
  },

  getTrendData: async (hours = 24): Promise<TrendDataPoint[]> => {
    const response = await apiClient.get(`/stats/trend?hours=${hours}`);
    return response.data;
  },

  getTopQueries: async (limit = 10): Promise<TopQuery[]> => {
    const response = await apiClient.get(`/stats/top-queries?limit=${limit}`);
    return response.data;
  }
};

export default apiFunctions;
