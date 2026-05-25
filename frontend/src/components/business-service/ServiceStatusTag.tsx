import { Tag } from 'antd';
import {
  CheckCircleOutlined,
  ClockCircleOutlined,
  CloseCircleOutlined,
  MinusCircleOutlined,
  SyncOutlined,
} from '@ant-design/icons';

const statusConfig: Record<string, { color: string; icon: React.ReactNode; label: string }> = {
  // Order statuses
  in_progress: { color: 'processing', icon: <SyncOutlined />, label: '进行中' },
  pending: { color: 'warning', icon: <ClockCircleOutlined />, label: '待处理' },
  completed: { color: 'success', icon: <CheckCircleOutlined />, label: '已完成' },
  cancelled: { color: 'default', icon: <CloseCircleOutlined />, label: '已取消' },
  // Service statuses
  active: { color: 'success', icon: <CheckCircleOutlined />, label: '服务中' },
  expired: { color: 'error', icon: <CloseCircleOutlined />, label: '已过期' },
  archived: { color: 'default', icon: <MinusCircleOutlined />, label: '已归档' },
  // AI review statuses
  passed: { color: 'success', icon: <CheckCircleOutlined />, label: '预审通过' },
  warning: { color: 'warning', icon: <ClockCircleOutlined />, label: '需关注' },
  failed: { color: 'error', icon: <CloseCircleOutlined />, label: '预审不通过' },
  no_review: { color: 'default', icon: <MinusCircleOutlined />, label: '无需预审' },
  // Human review
  confirmed: { color: 'success', icon: <CheckCircleOutlined />, label: '已确认' },
  rejected: { color: 'error', icon: <CloseCircleOutlined />, label: '已驳回' },
  // Priority
  high: { color: 'error', icon: undefined, label: '高' },
  medium: { color: 'warning', icon: undefined, label: '中' },
  low: { color: 'default', icon: undefined, label: '低' },
};

interface ServiceStatusTagProps {
  status: string;
  type?: 'order' | 'service' | 'ai-review' | 'human-review' | 'priority';
}

export default function ServiceStatusTag({ status, type }: ServiceStatusTagProps): JSX.Element {
  const config = statusConfig[status] ?? { color: 'default', icon: undefined, label: status };
  return (
    <Tag color={config.color} icon={config.icon}>
      {config.label}
    </Tag>
  );
}
