import { create } from 'zustand';

interface UIState {
  sidebarCollapsed: boolean;
  pageTitle: string;
  toggleSidebar: () => void;
  setPageTitle: (title: string) => void;
}

export const useUIStore = create<UIState>((set) => ({
  sidebarCollapsed: false,
  pageTitle: '',
  toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
  setPageTitle: (title) => set({ pageTitle: title }),
}));
