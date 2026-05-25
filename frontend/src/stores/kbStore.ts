import { create } from 'zustand';

export interface KnowledgeBaseItem {
  id: string;
  name: string;
  description: string;
  document_count: number;
  index_status: string;
  created_at: string;
}

interface KBState {
  knowledgeBases: KnowledgeBaseItem[];
  loading: boolean;
  setKnowledgeBases: (kbs: KnowledgeBaseItem[]) => void;
  setLoading: (loading: boolean) => void;
}

export const useKBStore = create<KBState>((set) => ({
  knowledgeBases: [],
  loading: false,
  setKnowledgeBases: (kbs) => set({ knowledgeBases: kbs }),
  setLoading: (loading) => set({ loading }),
}));
