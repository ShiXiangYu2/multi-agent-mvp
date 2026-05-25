import { useEffect, useState } from 'react';
import {
  Card,
  Col,
  Empty,
  Row,
  Space,
  Table,
  Tag,
  Typography,
} from 'antd';
import { FileTextOutlined } from '@ant-design/icons';
import { apiClient } from '../api/client';

const { Title, Text } = Typography;

interface ReportData {
  id: string;
  customer_company_id: string;
  company_name: string;
  report_type: string;
  period: string;
  status: string;
  summary: string;
  created_at: string;
}

const reportTypeMap: Record<string, { color: string; label: string }> = {
  monthly: { color: 'blue', label: '月度报告' },
  delivery: { color: 'green', label: '交付报告' },
  annual: { color: 'purple', label: '年度报告' },
};

const reportStatusMap: Record<string, { color: string; label: string }> = {
  draft: { color: 'orange', label: '草稿' },
  confirmed: { color: 'green', label: '已确认' },
  delivered: { color: 'blue', label: '已交付' },
};

export default function ReportCenter(): JSX.Element {
  const [reports, setReports] = useState<ReportData[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    async function fetchData() {
      setLoading(true);
      try {
        const data = await apiClient.get('reports?page=1&page_size=50').json<ReportData[]>();
        setReports(data);
      } catch {
        setReports([]);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  const columns = [
    { title: '企业名称', dataIndex: 'company_name', key: 'company_name' },
    {
      title: '报告类型',
      dataIndex: 'report_type',
      key: 'report_type',
      width: 120,
      render: (v: string) => {
        const r = reportTypeMap[v] ?? { color: 'default', label: v };
        return <Tag color={r.color}>{r.label}</Tag>;
      },
    },
    { title: '报告期间', dataIndex: 'period', key: 'period', width: 140 },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (v: string) => {
        const s = reportStatusMap[v] ?? { color: 'default', label: v };
        return <Tag color={s.color}>{s.label}</Tag>;
      },
    },
    { title: '摘要', dataIndex: 'summary', key: 'summary', ellipsis: true },
    { title: '生成时间', dataIndex: 'created_at', key: 'created_at', width: 120 },
  ];

  const total = reports.length;
  const delivered = reports.filter((r) => r.status === 'delivered').length;
  const pending = reports.filter((r) => r.status === 'draft').length;

  return (
    <>
      <section className="page-heading">
        <Title level={2}>报告中心</Title>
        <Text type="secondary">月度报告和交付报告管理 — 为客户提供透明的服务交付证明</Text>
      </section>

      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col span={8}>
          <Card size="small">
            <Space>
              <FileTextOutlined style={{ fontSize: 24, color: '#2563EB' }} />
              <div>
                <Text type="secondary">报告总数</Text>
                <Title level={3} style={{ margin: 0 }}>{total}</Title>
              </div>
            </Space>
          </Card>
        </Col>
        <Col span={8}>
          <Card size="small">
            <Space>
              <FileTextOutlined style={{ fontSize: 24, color: '#10B981' }} />
              <div>
                <Text type="secondary">已交付</Text>
                <Title level={3} style={{ margin: 0, color: '#10B981' }}>{delivered}</Title>
              </div>
            </Space>
          </Card>
        </Col>
        <Col span={8}>
          <Card size="small">
            <Space>
              <FileTextOutlined style={{ fontSize: 24, color: '#F59E0B' }} />
              <div>
                <Text type="secondary">草稿待确认</Text>
                <Title level={3} style={{ margin: 0, color: '#F59E0B' }}>{pending}</Title>
              </div>
            </Space>
          </Card>
        </Col>
      </Row>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={reports}
        loading={loading}
        pagination={{ pageSize: 20 }}
        locale={{ emptyText: <Empty description="暂无报告" /> }}
      />
    </>
  );
}
