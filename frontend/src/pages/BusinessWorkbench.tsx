import { Card, Col, Row, Space, Typography } from 'antd';
import {
  AlertOutlined,
  ClockCircleOutlined,
  FileSearchOutlined,
  TeamOutlined,
} from '@ant-design/icons';
import { BusinessMetricCard, TodoList, type TodoItem } from '../components/business-service';

const { Title, Text } = Typography;

const pendingTodos: TodoItem[] = [
  { id: '1', title: '南京XX科技 — 工商注册材料待补', type: 'urgent', deadline: '2026-05-27' },
  { id: '2', title: '上海YY贸易 — 代理记账票据缺失', type: 'urgent', deadline: '2026-05-26' },
  { id: '3', title: '深圳ZZ咨询 — 食品经营许可证材料预审完成待复核', type: 'warning', deadline: '2026-05-28' },
  { id: '4', title: '北京AA文化 — 商标注册申请文件需确认', type: 'warning', deadline: '2026-06-01' },
  { id: '5', title: '广州BB科技 — 月度财务报告生成待确认', type: 'info', deadline: '2026-06-05' },
];

const expiringTodos: TodoItem[] = [
  { id: '6', title: '杭州CC电商 — 代理记账服务即将到期', type: 'urgent', deadline: '2026-06-15' },
  { id: '7', title: '成都DD设计 — 营业执照年检提醒', type: 'warning', deadline: '2026-06-30' },
  { id: '8', title: '南京EE科技 — 许可证到期续费', type: 'info', deadline: '2026-07-01' },
];

export default function BusinessWorkbench(): JSX.Element {
  return (
    <>
      <section className="page-heading">
        <Title level={2}>运营工作台</Title>
        <Text type="secondary">管理每日交付压力 — 待办、逾期风险、AI 预审队列和续费机会</Text>
      </section>

      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <BusinessMetricCard
            label="进行中工单"
            value={18}
            color="#2563EB"
            icon={<ClockCircleOutlined />}
          />
        </Col>
        <Col span={6}>
          <BusinessMetricCard
            label="待补材料"
            value={9}
            color="#F59E0B"
            icon={<FileSearchOutlined />}
          />
        </Col>
        <Col span={6}>
          <BusinessMetricCard
            label="待复核预审"
            value={5}
            color="#F97316"
            icon={<AlertOutlined />}
          />
        </Col>
        <Col span={6}>
          <BusinessMetricCard
            label="服务客户数"
            value={42}
            color="#10B981"
            icon={<TeamOutlined />}
          />
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col span={12}>
          <Card title="今日待处理" size="small">
            <TodoList items={pendingTodos} emptyText="暂无待处理事项" />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="到期与续费提醒" size="small">
            <TodoList items={expiringTodos} emptyText="暂无到期提醒" />
          </Card>
        </Col>
      </Row>
    </>
  );
}
