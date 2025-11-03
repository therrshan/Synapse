import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface ChatRequest {
  query: string;
  system_prompt?: string;
  temperature?: number;
  max_tokens?: number;
  force_model?: string;
  force_task_type?: string;
}

export interface ChatResponse {
  query: string;
  response: string;
  model_used: string;
  task_type: string;
  latency_ms: number;
  tokens_used: number;
  cost_estimate: number;
  metadata: Record<string, any>;
}

export interface MultiModelRequest {
  query: string;
  num_models: number;
  system_prompt?: string;
  temperature?: number;
  max_tokens?: number;
}

export interface MultiModelResponse {
  query: string;
  responses: ChatResponse[];
  total_latency_ms: number;
  total_tokens: number;
  total_cost: number;
}

export interface ModelInfo {
  name: string;
  model_type: string;
  model_id: string;
  capabilities: string[];
  avg_latency_ms: number;
  cost_per_1k_tokens: number;
  max_context_length: number;
}

export interface ModelsListResponse {
  models: ModelInfo[];
  total_count: number;
}

export interface HealthCheckResponse {
  status: string;
  models: Record<string, boolean>;
  healthy_count: number;
  total_count: number;
}

// API Functions
export const apiService = {
  // Chat endpoints
  async chat(request: ChatRequest, sessionId?: string): Promise<ChatResponse> {
    const headers: Record<string, string> = {};
    
    if (sessionId) {
      headers['X-Session-ID'] = sessionId;
    }
    
    const response = await api.post<ChatResponse>('/chat/', request, { headers });
    return response.data;
  },

  async compareModels(request: MultiModelRequest): Promise<MultiModelResponse> {
    const response = await api.post<MultiModelResponse>('/chat/compare', request);
    return response.data;
  },

  // Model management
  async listModels(): Promise<ModelsListResponse> {
    const response = await api.get<ModelsListResponse>('/models');
    return response.data;
  },

  async checkHealth(): Promise<HealthCheckResponse> {
    const response = await api.get<HealthCheckResponse>('/models/health');
    return response.data;
  },

  async getStrategy(): Promise<{ strategy: string; message: string }> {
    const response = await api.get('/models/strategy');
    return response.data;
  },

  async updateStrategy(strategy: string): Promise<{ strategy: string; message: string }> {
    const response = await api.post('/models/strategy', { strategy });
    return response.data;
  },

  // Metrics endpoints
  async getMetricsSummary(): Promise<any> {
    const response = await api.get('/models/metrics/summary');
    return response.data;
  },

  async getMetricsTimeseries(hours: number = 24, intervalMinutes: number = 60): Promise<any> {
    const response = await api.get('/models/metrics/timeseries', {
      params: { hours, interval_minutes: intervalMinutes }
    });
    return response.data;
  },
};

export default api;