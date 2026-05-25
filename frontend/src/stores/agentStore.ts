import { create } from 'zustand';

export interface AgentItem {
  id: string;
  name: string;
  role_description: string;
  status: string;
  model_profile_id: string | null;
  created_at: string;
  updated_at?: string;
}

interface AgentState {
  agents: AgentItem[];
  selectedAgentId: string | null;
  loading: boolean;
  setAgents: (agents: AgentItem[]) => void;
  setSelectedAgentId: (id: string | null) => void;
  setLoading: (loading: boolean) => void;
}

export const useAgentStore = create<AgentState>((set) => ({
  agents: [],
  selectedAgentId: null,
  loading: false,
  setAgents: (agents) => set({ agents }),
  setSelectedAgentId: (id) => set({ selectedAgentId: id }),
  setLoading: (loading) => set({ loading }),
}));
