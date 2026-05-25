import { useEffect, useState } from 'react';
import {
  Card,
  Col,
  Empty,
  Row,
  Select,
  Space,
  Table,
  Tag,
  Typography,
} from 'antd';
import { apiClient } from '../api/client';

const { Title, Text } = Typography;

interface MaterialSubmission {
  id: string;
  service_order_id: string;
  status: string;
  filename: string;
  submitted_at: string;
  material_requirement: {
    id: string;
    name: string;
    key: string;
  };
}

export default function MaterialCenter(): JSX.Element {
  const [materials, setMaterials] = useState<MaterialSubmission[]>([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string | undefined>();

  useEffect(() => {
    async function fetchData() {
      setLoading(true);
      try {
        const params = new URLSearchParams({ page: '1', page_size: '50' });
        if (statusFilter) params.set('status', statusFilter);
        const data = await apiClient.get(`materials/submissions?${params}`).json<MaterialSubmission[]>();
        setMaterials(data);
      } catch {
        setMaterials([]);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [statusFilter]);

  const stats = {
    total: materials.length,
    pending: materials.filter((m) => m.status === 'missing').length,
    uploaded: materials.filter((m) => m.status === 'uploaded').length,
  };

  const columns = [
    {
      title: '材料名称',
      key: 'material_name',
      width: 200,
      render: (_: unknown, record: MaterialSubmission) =>
        record.material_requirement?.name || record.filename || '-',
    },
    {
      title: '所属工单',
      dataIndex: 'service_order_id',
      key: 'service_order_id',
      width: 100,
      ellipsis: true,
    },
    {
      title: '上传状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => (
        <Tag color={status === 'uploaded' ? 'green' : 'orange'}>
          {status === 'uploaded' ? '已上传' : '待上传'}
        </Tag>
      ),
    },
    {
      title: '上传时间',
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      width: 120,
      render: (val: string) => (val ? new Date(val).toLocaleString('zh-CN') : '-'),
    },
  ];

  return (
    <>
      <section className="page-heading">
        <Title level={2}>材料中心</Title>
        <Text type="secondary">
          跨工单材料清单、上传状态和 AI 预审结果管理 — 预审结果必须经人工确认后方可进入下一节点
        </Text>
      </section>

      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Card size="small">
            <Text type="secondary">材料总数</Text>
            <Title level={3}>{stats.total}</Title>
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Text type="secondary">待上传</Text>
            <Title level={3} style={{ color: '#F59E0B' }}>{stats.pending}</Title>
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Text type="secondary">已上传</Text>
            <Title level={3} style={{ color: '#10B981' }}>{stats.uploaded}</Title>
          </Card>
        </Col>
      </Row>

      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        <Space>
          <Select
            placeholder="上传状态"
            value={statusFilter}
            allowClear
            onChange={(v) => setStatusFilter(v)}
            options={[
              { value: 'uploaded', label: '已上传' },
              { value: 'missing', label: '待上传' },
            ]}
            style={{ width: 160 }}
          />
        </Space>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={materials}
          loading={loading}
          pagination={{ pageSize: 20 }}
          locale={{ emptyText: <Empty description="暂无材料记录" /> }}
        />
      </Space>
    </>
  );
}
