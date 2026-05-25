import { Outlet, useLocation, useNavigate } from 'react-router-dom';
import {
  ApiOutlined,
  AuditOutlined,
  BarChartOutlined,
  ClockCircleOutlined,
  CommentOutlined,
  DashboardOutlined,
  DesktopOutlined,
  FileSearchOutlined,
  RobotOutlined,
  SettingOutlined,
  TeamOutlined,
} from '@ant-design/icons';
import type { MenuProps } from 'antd';
import { Layout, Menu, Space, Tag, Typography } from 'antd';
import { useEffect, useMemo } from 'react';
import { useUIStore } from '../../stores/uiStore';

const { Sider, Header, Content } = Layout;
const { Text } = Typography;

type MenuItem = Required<MenuProps>['items'][number];

const menuItems: MenuItem[] = [
  { key: '/', icon: <ApiOutlined />, label: '工作台' },
  { key: '/workbench', icon: <DesktopOutlined />, label: '运营工作台' },
  { key: '/customers', icon: <TeamOutlined />, label: '客户企业' },
  { key: '/orders', icon: <ClockCircleOutlined />, label: '服务工单' },
  { key: '/materials', icon: <FileSearchOutlined />, label: '材料中心' },
  { key: '/knowledge-assistant', icon: <CommentOutlined />, label: '知识助手' },
  { key: '/reports', icon: <BarChartOutlined />, label: '报告中心' },
  { key: '/portal', icon: <DesktopOutlined />, label: '客户门户' },
  { key: '/dashboard', icon: <DashboardOutlined />, label: 'Dashboard' },
  { key: '/agents', icon: <RobotOutlined />, label: 'Agent 管理' },
  { key: '/knowledge', icon: <AuditOutlined />, label: '知识库' },
  { key: '/settings', icon: <SettingOutlined />, label: '设置' },
];

const menuKeyMap: Record<string, string> = {
  '/workbench': '运营工作台',
  '/customers': '客户企业',
  '/orders': '服务工单',
  '/materials': '材料中心',
  '/knowledge-assistant': '知识助手',
  '/reports': '报告中心',
  '/portal': '客户门户',
  '/': '工作台',
  '/dashboard': 'Dashboard',
  '/agents': 'Agent 管理',
  '/knowledge': '知识库',
  '/settings': '设置',
};

function resolveSelectedKey(pathname: string): string {
  const parts = pathname.split('/').filter(Boolean);
  if (parts.length >= 2 && parts[0] === 'customers') return '/customers';
  if (parts.length >= 2 && parts[0] === 'orders') return '/orders';
  if (parts.length >= 2 && parts[0] === 'agents') return '/agents';
  if (pathname.startsWith('/workbench')) return '/workbench';
  if (pathname.startsWith('/portal')) return '/portal';
  return pathname;
}

export default function AppLayout(): JSX.Element {
  const navigate = useNavigate();
  const location = useLocation();
  const { pageTitle } = useUIStore();

  const selectedKey = useMemo(() => resolveSelectedKey(location.pathname), [location.pathname]);

  useEffect(() => {
    useUIStore.setState({ pageTitle: menuKeyMap[selectedKey] ?? '' });
  }, [selectedKey]);

  return (
    <Layout className="app-shell">
      <Sider width={240} className="app-sider">
        <div className="brand">企服 AI 工作台</div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          style={{ background: 'transparent', borderRight: 0 }}
          onClick={({ key }) => navigate(key)}
          items={menuItems}
        />
        <div className="sider-status">
          <span className="status-dot" />
          Hermes Runner ready
        </div>
      </Sider>
      <Layout>
        <Header className="app-header">
          <Space>
            <Tag color="blue">v2.2</Tag>
            <Text strong>{pageTitle || '工作台'}</Text>
          </Space>
          <Space>
            <Tag color="purple">Default Runner: Hermes</Tag>
          </Space>
        </Header>
        <Content className="app-content">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
