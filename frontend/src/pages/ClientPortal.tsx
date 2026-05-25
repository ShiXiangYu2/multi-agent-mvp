import { Card, Col, Descriptions, Empty, Row, Space, Table, Tag, Typography } from 'antd';
import {
  CheckCircleOutlined,
  ClockCircleOutlined,
  FileTextOutlined,
  WarningOutlined,
} from '@ant-design/icons';
import { BusinessMetricCard, ServiceStatusTag } from '../components/business-service';

const { Title, Text, Paragraph } = Typography;

// Mock data for the customer portal demo
const serviceOrders = [
  {
    id: 'ord_001',
    service_type: '工商注册',
    status: 'in_progress',
    current_node: '材料审核',
    assignee: '张专员',
    deadline: '2026-06-15',
    updated_at: '2026-05-24',
  },
  {
    id: 'ord_002',
    service_type: '代理记账报税',
    status: 'in_progress',
    current_node: '票据归集',
    assignee: '李会计',
    deadline: '每月5日',
    updated_at: '2026-05-23',
  },
];

const pendingMaterials = [
  { name: '营业执照副本复印件', status: 'missing', note: '请提供清晰彩色扫描件' },
  { name: '法人身份证复印件', status: 'missing', note: '正反面复印在同一页' },
  { name: '注册地址证明', status: 'uploaded', review: 'passed', note: '已上传，预审通过' },
  { name: '公司章程', status: 'uploaded', review: 'pending', note: '已上传，待 AI 预审' },
];

const recentReports = [
  { period: '2026年4月', type: '月度报告', status: 'delivered', summary: '本月收入状况良好，各项指标正常' },
  { period: '2026年3月', type: '月度报告', status: 'delivered', summary: '完成季度税务申报，无异常事项' },
];

export default function ClientPortal(): JSX.Element {
  return (
    <>
      <section className="page-heading">
        <Title level={2}>客户门户 — 我的服务</Title>
        <Text type="secondary">
          查看服务进度、待处理事项、材料清单和交付报告。本门户为客户自助查询入口
        </Text>
      </section>

      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <BusinessMetricCard label="服务中" value={2} color="#2563EB" icon={<ClockCircleOutlined />} />
        </Col>
        <Col span={6}>
          <BusinessMetricCard label="待处理事项" value={3} color="#F59E0B" icon={<WarningOutlined />} />
        </Col>
        <Col span={6}>
          <BusinessMetricCard label="待补材料" value={2} color="#DC2626" icon={<WarningOutlined />} />
        </Col>
        <Col span={6}>
          <BusinessMetricCard label="最近报告" value={2} color="#10B981" icon={<FileTextOutlined />} />
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col span={16}>
          <Card title="当前服务" style={{ marginBottom: 16 }}>
            <Table
              rowKey="id"
              dataSource={serviceOrders}
              pagination={false}
              locale={{ emptyText: <Empty description="暂无服务" /> }}
              columns={[
                { title: '服务类型', dataIndex: 'service_type', key: 'service_type' },
                {
                  title: '状态',
                  dataIndex: 'status',
                  key: 'status',
                  render: (v: string) => <ServiceStatusTag status={v} type="order" />,
                },
                { title: '当前节点', dataIndex: 'current_node', key: 'current_node' },
                { title: '负责人', dataIndex: 'assignee', key: 'assignee' },
                { title: '预计完成', dataIndex: 'deadline', key: 'deadline' },
              ]}
            />
          </Card>

          <Card title="待补材料" style={{ marginBottom: 16 }}>
            <Table
              rowKey="name"
              dataSource={pendingMaterials}
              pagination={false}
              locale={{ emptyText: <Empty description="暂无待补材料" /> }}
              columns={[
                { title: '材料名称', dataIndex: 'name', key: 'name' },
                {
                  title: '状态',
                  dataIndex: 'status',
                  key: 'status',
                  render: (v: string) => (
                    <Tag color={v === 'uploaded' ? 'green' : 'red'} icon={v === 'uploaded' ? <CheckCircleOutlined /> : <WarningOutlined />}>
                      {v === 'uploaded' ? '已上传' : '待上传'}
                    </Tag>
                  ),
                },
                { title: '说明', dataIndex: 'note', key: 'note' },
              ]}
            />
          </Card>

          <Card title="交付报告">
            <Table
              rowKey="period"
              dataSource={recentReports}
              pagination={false}
              locale={{ emptyText: <Empty description="暂无报告" /> }}
              columns={[
                { title: '报告期间', dataIndex: 'period', key: 'period' },
                { title: '类型', dataIndex: 'type', key: 'type' },
                {
                  title: '状态',
                  dataIndex: 'status',
                  key: 'status',
                  render: (v: string) => <Tag color={v === 'delivered' ? 'green' : 'orange'}>{v === 'delivered' ? '已交付' : '草稿'}</Tag>,
                },
                { title: '摘要', dataIndex: 'summary', key: 'summary' },
              ]}
            />
          </Card>
        </Col>

        <Col span={8}>
          <Card title="AI 助手" style={{ marginBottom: 16 }}>
            <Paragraph type="secondary">
              我是 AI 企服助手。您可以向我查询：
            </Paragraph>
            <ul style={{ paddingLeft: 16 }}>
              <li><Text type="secondary">当前服务进度</Text></li>
              <li><Text type="secondary">材料缺失原因和处理建议</Text></li>
              <li><Text type="secondary">月度报告内容说明</Text></li>
              <li><Text type="secondary">续费和到期提醒</Text></li>
            </ul>
            <Paragraph type="secondary" style={{ marginTop: 12, fontSize: 12 }}>
              ⚠️ AI 回答仅供参考，税务结论、付款承诺等需以人工确认为准
            </Paragraph>
          </Card>

          <Card title="企业信息">
            <Descriptions column={1} size="small">
              <Descriptions.Item label="企业名称">南京XX科技有限公司</Descriptions.Item>
              <Descriptions.Item label="服务状态"><Tag color="green">服务中</Tag></Descriptions.Item>
              <Descriptions.Item label="专属顾问">张专员 (138-0000-0000)</Descriptions.Item>
              <Descriptions.Item label="加入时间">2026-01-15</Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>
      </Row>
    </>
  );
}
