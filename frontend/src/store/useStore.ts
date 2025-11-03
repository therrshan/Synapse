import { create } from 'zustand';
import type { ChatResponse, ModelInfo } from '../services/api';

interface ChatMessage extends ChatResponse {
  timestamp: Date;
}

interface AppState {
  // Models
  models: ModelInfo[];
  currentStrategy: string;
  
  // Chat history
  chatHistory: ChatMessage[];
  currentSessionId: string | null;
  
  // UI state
  isLoading: boolean;
  error: string | null;
  
  // Actions
  setModels: (models: ModelInfo[]) => void;
  setStrategy: (strategy: string) => void;
  addChatMessage: (message: ChatResponse) => void;
  clearChatHistory: () => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setSessionId: (sessionId: string) => void;
  createNewSession: () => void;
}

export const useStore = create<AppState>((set) => ({
  // Initial state
  models: [],
  currentStrategy: 'balanced',
  chatHistory: [],
  currentSessionId: null,
  isLoading: false,
  error: null,
  
  // Actions
  setModels: (models) => set({ models }),
  
  setStrategy: (strategy) => set({ currentStrategy: strategy }),
  
  addChatMessage: (message) => set((state) => ({
    chatHistory: [
      ...state.chatHistory,
      { ...message, timestamp: new Date() }
    ],
    currentSessionId: message.metadata?.session_id || state.currentSessionId
  })),
  
  clearChatHistory: () => set({ chatHistory: [], currentSessionId: null }),
  
  setLoading: (loading) => set({ isLoading: loading }),
  
  setError: (error) => set({ error }),
  
  setSessionId: (sessionId) => set({ currentSessionId: sessionId }),
  
  createNewSession: () => set({ currentSessionId: null, chatHistory: [] }),
}));