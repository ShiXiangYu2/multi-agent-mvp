import { Card, Col, Empty, Row, Space, Statistic, Typography } from 'antd';
import {
  RobotOutlined,
  MessageOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons';

const { Title, Text } = Typography;

export default function Dashboard(): JSX.Element {
  return (
    <>
      <section className="page-heading">
        <Title level={2}>Dashboard</Title>
        <Text type="secondary">平台运行概览与关键指标</Text>
      </section>
      <Row gutter={[16, 16]}>
        <Col span={6}>
          <Card>
            <Statistic
              title="活跃 Agent"
              value={3}
              prefix={<RobotOutlined />}
              valueStyle={{ color: '#2563EB' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="今日对话"
              value={12}
              prefix={<MessageOutlined />}
              valueStyle={{ color: '#6366F1' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="成功率"
              value={95}
              suffix="%"
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#10B981' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Pending 任务"
              value={2}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#F59E0B' }}
            />
          </Card>
        </Col>
      </Row>
      <Row gutter={[16, 16]} className="section-row">
        <Col span={14}>
          <Card title="Agent 分布" style={{ minHeight: 320 }}>
            <Empty description="图表占位：Agent 分布饼图" />
          </Card>
        </Col>
        <Col span={10}>
          <Card title="最近对话" style={{ minHeight: 320 }}>
            <Empty description="暂无最近对话" />
          </Card>
        </Col>
      </Row>
    </>
  );
}
