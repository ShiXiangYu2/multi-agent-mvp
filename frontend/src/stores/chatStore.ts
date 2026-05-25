import { create } from 'zustand';

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  citations?: Array<{ index: number; title: string }>;
}

interface ChatState {
  messages: ChatMessage[];
  isStreaming: boolean;
  connectionStatus: 'connected' | 'disconnected' | 'reconnecting';
  addMessage: (message: ChatMessage) => void;
  updateLastMessage: (content: string | ((prev: string) => string)) => void;
  setIsStreaming: (streaming: boolean) => void;
  setConnectionStatus: (status: ChatState['connectionStatus']) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  isStreaming: false,
  connectionStatus: 'connected',
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  updateLastMessage: (content) =>
    set((state) => {
      const msgs = [...state.messages];
      if (msgs.length > 0) {
        const last = msgs[msgs.length - 1];
        last.content = typeof content === 'function' ? content(last.content) : content;
      }
      return { messages: msgs };
    }),
  setIsStreaming: (streaming) => set({ isStreaming: streaming }),
  setConnectionStatus: (status) => set({ connectionStatus: status }),
  clearMessages: () => set({ messages: [] }),
}));
