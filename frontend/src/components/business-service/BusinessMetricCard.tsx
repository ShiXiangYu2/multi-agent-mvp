import { Card, Space, Typography } from 'antd';

const { Text, Title } = Typography;

interface BusinessMetricCardProps {
  label: string;
  value: number | string;
  color?: string;
  icon?: React.ReactNode;
  suffix?: string;
}

export default function BusinessMetricCard({ label, value, color, icon, suffix }: BusinessMetricCardProps): JSX.Element {
  return (
    <Card size="small" hoverable>
      <Space>
        {icon && <span style={{ fontSize: 24, color: color ?? '#2563EB' }}>{icon}</span>}
        <div>
          <Text type="secondary">{label}</Text>
          <Title level={3} style={{ margin: 0, color: color ?? 'inherit' }}>
            {value}{suffix && <Text style={{ fontSize: 14, color: '#94A3B8' }}> {suffix}</Text>}
          </Title>
        </div>
      </Space>
    </Card>
  );
}
