import { List, Tag, Typography } from 'antd';
import { ClockCircleOutlined, WarningOutlined } from '@ant-design/icons';

const { Text } = Typography;

export interface TodoItem {
  id: string;
  title: string;
  type: 'urgent' | 'warning' | 'info';
  deadline?: string;
  link?: string;
}

interface TodoListProps {
  items: TodoItem[];
  emptyText?: string;
}

const typeConfig: Record<string, { color: string; icon: React.ReactNode }> = {
  urgent: { color: '#DC2626', icon: <WarningOutlined style={{ color: '#DC2626' }} /> },
  warning: { color: '#F59E0B', icon: <WarningOutlined style={{ color: '#F59E0B' }} /> },
  info: { color: '#2563EB', icon: <ClockCircleOutlined style={{ color: '#2563EB' }} /> },
};

export default function TodoList({ items, emptyText = '暂无待办' }: TodoListProps): JSX.Element {
  return (
    <List
      dataSource={items}
      locale={{ emptyText }}
      renderItem={(item) => {
        const cfg = typeConfig[item.type] ?? typeConfig.info;
        return (
          <List.Item
            style={{ cursor: item.link ? 'pointer' : 'default' }}
            onClick={() => {
              if (item.link) window.location.href = item.link;
            }}
          >
            <List.Item.Meta
              avatar={cfg.icon}
              title={
                <Text
                  strong={item.type === 'urgent'}
                  style={{ color: item.type === 'urgent' ? cfg.color : 'inherit' }}
                >
                  {item.title}
                </Text>
              }
              description={
                item.deadline && (
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    截止: {item.deadline}
                  </Text>
                )
              }
            />
            {item.type === 'urgent' && <Tag color="red">紧急</Tag>}
          </List.Item>
        );
      }}
    />
  );
}
