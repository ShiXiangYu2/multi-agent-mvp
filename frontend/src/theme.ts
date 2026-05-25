import type { ThemeConfig } from 'antd';

export const themeConfig: ThemeConfig = {
  token: {
    colorPrimary: '#2563EB',
    colorSuccess: '#10B981',
    colorWarning: '#F59E0B',
    colorError: '#DC2626',
    colorInfo: '#6366F1',
    borderRadius: 6,
    fontFamily:
      'Inter, "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
  },
  components: {
    Layout: {
      bodyBg: '#F8FAFC',
      headerBg: '#FFFFFF',
      siderBg: '#0F172A'
    },
    Table: {
      cellPaddingBlock: 10
    },
    Button: {
      borderRadius: 6
    },
    Card: {
      borderRadiusLG: 8
    }
  }
};
