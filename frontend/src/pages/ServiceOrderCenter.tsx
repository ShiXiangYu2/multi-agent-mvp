import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Button,
  Empty,
  Input,
  Modal,
  Select,
  Space,
  Table,
  Tag,
  Typography,
} from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { apiClient } from '../api/client';
import type { ServiceCatalog } from '../stores/businessServiceStore';

const { Title, Text } = Typography;

interface ServiceOrder {
  id: string;
  customer_company: {
    id: string;
    name: string;
  };
  service_catalog: {
    id: string;
    service_type: string;
    name: string;
  };
  title: string;
  status: string;
  priority: string;
  owner_user_id: string | null;
  due_at: string | null;
  created_at: string;
}

const orderStatusMap: Record<string, { color: string; label: string }> = {
  in_progress: { color: 'blue', label: '进行中' },
  pending_acceptance: { color: 'orange', label: '待接单' },
  waiting_customer_materials: { color: 'purple', label: '待客户材料' },
  waiting_human_review: { color: 'geekblue', label: '待复核' },
  completed: { color: 'green', label: '已完成' },
  cancelled: { color: 'default', label: '已取消' },
};

const priorityMap: Record<string, { color: string; label: string }> = {
  high: { color: 'red', label: '高' },
  normal: { color: 'default', label: '普通' },
  low: { color: 'default', label: '低' },
};

interface CreateForm {
  customer_company_id: string;
  service_catalog_id: string;
  title: string;
}

const initialCreateForm: CreateForm = {
  customer_company_id: '',
  service_catalog_id: '',
  title: '',
};

export default function ServiceOrderCenter(): JSX.Element {
  const navigate = useNavigate();
  const [orders, setOrders] = useState<ServiceOrder[]>([]);
  const [catalogs, setCatalogs] = useState<ServiceCatalog[]>([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string | undefined>();
  const [createOpen, setCreateOpen] = useState(false);
  const [createForm, setCreateForm] = useState<CreateForm>(initialCreateForm);
  const [page, setPage] = useState(1);

  useEffect(() => {
    async function fetchCatalogs() {
      try {
        const data = await apiClient.get('service-catalogs').json<ServiceCatalog[]>();
        setCatalogs(data);
      } catch {
        setCatalogs([]);
      }
    }
    fetchCatalogs();
  }, []);

  useEffect(() => {
    async function fetchData() {
      setLoading(true);
      try {
        const params = new URLSearchParams({ page: '1', page_size: '50' });
        if (statusFilter) params.set('status', statusFilter);
        const data = await apiClient.get(`service-orders?${params}`).json<ServiceOrder[]>();
        setOrders(data);
      } catch {
        setOrders([]);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [statusFilter]);

  async function handleCreate() {
    try {
      await apiClient.post('service-orders', { json: createForm }).json();
      setCreateOpen(false);
      setCreateForm(initialCreateForm);
      const data = await apiClient.get('service-orders?page=1&page_size=50').json<ServiceOrder[]>();
      setOrders(data);
    } catch {
      // handle silently
    }
  }

  const columns = [
    {
      title: '企业名称',
      key: 'company_name',
      render: (_: unknown, record: ServiceOrder) => record.customer_company?.name ?? '-',
    },
    {
      title: '服务类型',
      key: 'service_type',
      render: (_: unknown, record: ServiceOrder) => (
        <Tag color="blue">{record.service_catalog?.name ?? '-'}</Tag>
      ),
    },
    { title: '工单标题', dataIndex: 'title', key: 'title', ellipsis: true },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 120,
      render: (status: string) => {
        const s = orderStatusMap[status] ?? { color: 'default', label: status };
        return <Tag color={s.color}>{s.label}</Tag>;
      },
    },
    { title: '负责人', dataIndex: 'owner_user_id', key: 'owner_user_id', width: 100 },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      width: 80,
      render: (p: string) => {
        const m = priorityMap[p] ?? { color: 'default', label: p };
        return <Tag color={m.color}>{m.label}</Tag>;
      },
    },
    { title: '截止时间', dataIndex: 'due_at', key: 'due_at', width: 120 },
    {
      title: '操作',
      key: 'action',
      width: 100,
      render: (_: unknown, record: ServiceOrder) => (
        <Button type="link" onClick={() => navigate(`/orders/${record.id}`)}>
          查看
        </Button>
      ),
    },
  ];

  return (
    <>
      <section className="page-heading">
        <Title level={2}>服务工单中心</Title>
        <Text type="secondary">统一管理工商注册、代理记账、资质许可、知识产权、变更注销工单</Text>
      </section>
      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        <Space>
          <Select
            placeholder="工单状态"
            value={statusFilter}
            allowClear
            onChange={(v) => setStatusFilter(v)}
            options={[
              { value: 'in_progress', label: '进行中' },
              { value: 'pending_acceptance', label: '待接单' },
              { value: 'waiting_customer_materials', label: '待客户材料' },
              { value: 'waiting_human_review', label: '待复核' },
              { value: 'completed', label: '已完成' },
              { value: 'cancelled', label: '已取消' },
            ]}
            style={{ width: 160 }}
          />
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateOpen(true)}>
            创建工单
          </Button>
        </Space>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={orders}
          loading={loading}
          pagination={{ current: page, onChange: setPage, pageSize: 20 }}
          locale={{ emptyText: <Empty description="暂无服务工单" /> }}
        />
      </Space>

      <Modal
        title="创建服务工单"
        open={createOpen}
        onOk={handleCreate}
        onCancel={() => {
          setCreateOpen(false);
          setCreateForm(initialCreateForm);
        }}
        okText="创建"
        cancelText="取消"
      >
        <Space direction="vertical" style={{ width: '100%' }}>
          <div>
            <Text>客户企业 ID</Text>
            <Input
              value={createForm.customer_company_id}
              onChange={(e) => setCreateForm({ ...createForm, customer_company_id: e.target.value })}
              placeholder="请输入客户企业 ID"
            />
          </div>
          <div>
            <Text>服务目录</Text>
            <Select
              value={createForm.service_catalog_id || undefined}
              onChange={(v) => setCreateForm({ ...createForm, service_catalog_id: v })}
              placeholder="选择服务类型"
              options={catalogs.map((c) => ({ value: c.id, label: c.name }))}
              style={{ width: '100%' }}
            />
          </div>
          <div>
            <Text>工单标题</Text>
            <Input
              value={createForm.title}
              onChange={(e) => setCreateForm({ ...createForm, title: e.target.value })}
              placeholder="输入工单标题"
            />
          </div>
        </Space>
      </Modal>
    </>
  );
}
