import { useEffect, useState } from 'react';
import {
  Button,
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
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  FileSearchOutlined,
  WarningOutlined,
} from '@ant-design/icons';
import { apiClient } from '../api/client';

const { Title, Text } = Typography;

interface MaterialSubmission {
  id: string;
  order_id: string;
  material_name: string;
  status: string;
  ai_review_status: string;
  ai_review_result: string;
  human_review_status: string;
  uploaded_at: string;
}

const aiReviewStatusMap: Record<string, { color: string; icon: JSX.Element; label: string }> = {
  passed: { color: 'green', icon: <CheckCircleOutlined />, label: '预审通过' },
  warning: { color: 'orange', icon: <WarningOutlined />, label: '需关注' },
  failed: { color: 'red', icon: <CloseCircleOutlined />, label: '预审不通过' },
  pending: { color: 'default', icon: <FileSearchOutlined />, label: '待预审' },
  no_review: { color: 'default', icon: <FileSearchOutlined />, label: '无需预审' },
};

const humanReviewStatusMap: Record<string, { color: string; label: string }> = {
  confirmed: { color: 'green', label: '已确认' },
  rejected: { color: 'red', label: '已驳回' },
  pending: { color: 'orange', label: '待复核' },
};

export default function MaterialCenter(): JSX.Element {
  const [materials, setMaterials] = useState<MaterialSubmission[]>([]);
  const [loading, setLoading] = useState(false);
  const [aiFilter, setAiFilter] = useState<string | undefined>();
  const [humanFilter, setHumanFilter] = useState<string | undefined>();

  useEffect(() => {
    async function fetchData() {
      setLoading(true);
      try {
        const params = new URLSearchParams({ page: '1', page_size: '50' });
        if (aiFilter) params.set('ai_review_status', aiFilter);
        if (humanFilter) params.set('human_review_status', humanFilter);
        const data = await apiClient.get(`materials?${params}`).json<MaterialSubmission[]>();
        setMaterials(data);
      } catch {
        setMaterials([]);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [aiFilter, humanFilter]);

  const stats = {
    total: materials.length,
    pending: materials.filter((m) => m.ai_review_status === 'pending').length,
    warning: materials.filter((m) => m.ai_review_status === 'warning').length,
    passed: materials.filter((m) => m.ai_review_status === 'passed').length,
    needHuman: materials.filter((m) => m.human_review_status === 'pending').length,
  };

  const columns = [
    { title: '材料名称', dataIndex: 'material_name', key: 'material_name' },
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
      title: 'AI 预审',
      dataIndex: 'ai_review_status',
      key: 'ai_review_status',
      width: 120,
      render: (status: string) => {
        const s = aiReviewStatusMap[status] ?? { color: 'default', icon: null, label: status };
        return (
          <Tag color={s.color} icon={s.icon}>
            {s.label}
          </Tag>
        );
      },
    },
    { title: 'AI 建议', dataIndex: 'ai_review_result', key: 'ai_review_result', ellipsis: true },
    {
      title: '人工复核',
      dataIndex: 'human_review_status',
      key: 'human_review_status',
      width: 100,
      render: (status: string) => {
        const s = humanReviewStatusMap[status] ?? { color: 'default', label: status };
        return <Tag color={s.color}>{s.label}</Tag>;
      },
    },
    { title: '上传时间', dataIndex: 'uploaded_at', key: 'uploaded_at', width: 120 },
  ];

  return (
    <>
      <section className="page-heading">
        <Title level={2}>材料中心</Title>
        <Text type="secondary">
          材料清单、上传状态、AI 预审结果和人工复核管理 — 预审结果必须经人工确认后方可进入下一节点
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
            <Text type="secondary">待 AI 预审</Text>
            <Title level={3} style={{ color: '#F59E0B' }}>{stats.pending}</Title>
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Text type="secondary">需关注</Text>
            <Title level={3} style={{ color: '#F97316' }}>{stats.warning}</Title>
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Text type="secondary">待人工复核</Text>
            <Title level={3} style={{ color: '#DC2626' }}>{stats.needHuman}</Title>
          </Card>
        </Col>
      </Row>

      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        <Space>
          <Select
            placeholder="AI 预审状态"
            value={aiFilter}
            allowClear
            onChange={(v) => setAiFilter(v)}
            options={[
              { value: 'pending', label: '待预审' },
              { value: 'passed', label: '预审通过' },
              { value: 'warning', label: '需关注' },
              { value: 'failed', label: '预审不通过' },
            ]}
            style={{ width: 160 }}
          />
          <Select
            placeholder="人工复核状态"
            value={humanFilter}
            allowClear
            onChange={(v) => setHumanFilter(v)}
            options={[
              { value: 'pending', label: '待复核' },
              { value: 'confirmed', label: '已确认' },
              { value: 'rejected', label: '已驳回' },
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
