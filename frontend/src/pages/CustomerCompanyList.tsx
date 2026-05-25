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
import { PlusOutlined, SearchOutlined } from '@ant-design/icons';
import { apiClient } from '../api/client';
import type { CustomerCompany } from '../stores/businessServiceStore';

const { Title, Text } = Typography;

const industryOptions = [
  { value: '科技', label: '科技' },
  { value: '商贸', label: '商贸' },
  { value: '服务', label: '服务' },
  { value: '制造', label: '制造' },
  { value: '建筑', label: '建筑' },
  { value: '其他', label: '其他' },
];

const serviceStatusMap: Record<string, { color: string; label: string }> = {
  active: { color: 'green', label: '服务中' },
  pending: { color: 'orange', label: '待开始' },
  expired: { color: 'red', label: '已过期' },
  archived: { color: 'default', label: '已归档' },
};

interface CreateForm {
  name: string;
  unified_social_credit_code: string;
  industry: string;
  scale: string;
  legal_representative: string;
}

const initialCreateForm: CreateForm = {
  name: '',
  unified_social_credit_code: '',
  industry: '科技',
  scale: '小型',
  legal_representative: '',
};

export default function CustomerCompanyList(): JSX.Element {
  const navigate = useNavigate();
  const [customers, setCustomers] = useState<CustomerCompany[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchText, setSearchText] = useState('');
  const [industryFilter, setIndustryFilter] = useState<string | undefined>();
  const [createOpen, setCreateOpen] = useState(false);
  const [createForm, setCreateForm] = useState<CreateForm>(initialCreateForm);
  const [page, setPage] = useState(1);

  useEffect(() => {
    async function fetchData() {
      setLoading(true);
      try {
        const data = await apiClient.get('customer-companies?page=1&page_size=50').json<CustomerCompany[]>();
        setCustomers(data);
      } catch {
        setCustomers([]);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  const filtered = customers.filter((c) => {
    if (searchText) {
      const q = searchText.toLowerCase();
      if (
        !c.name.toLowerCase().includes(q) &&
        !c.unified_social_credit_code.toLowerCase().includes(q) &&
        !(c.contacts?.[0]?.name ?? '').toLowerCase().includes(q)
      )
        return false;
    }
    if (industryFilter && c.industry !== industryFilter) return false;
    return true;
  });

  async function handleCreate() {
    try {
      await apiClient.post('customer-companies', { json: createForm }).json();
      setCreateOpen(false);
      setCreateForm(initialCreateForm);
      const data = await apiClient.get('customer-companies?page=1&page_size=50').json<CustomerCompany[]>();
      setCustomers(data);
    } catch {
      // handle silently
    }
  }

  const columns = [
    {
      title: '企业名称',
      dataIndex: 'name',
      key: 'name',
      render: (name: string, record: CustomerCompany) => (
        <Button type="link" onClick={() => navigate(`/customers/${record.id}`)}>
          {name}
        </Button>
      ),
    },
    { title: '统一社会信用代码', dataIndex: 'unified_social_credit_code', key: 'code', width: 180 },
    { title: '行业', dataIndex: 'industry', key: 'industry', width: 100 },
    { title: '规模', dataIndex: 'scale', key: 'scale', width: 80 },
    {
      title: '服务状态',
      dataIndex: 'business_status',
      key: 'business_status',
      width: 100,
      render: (status: string) => {
        const s = serviceStatusMap[status] ?? { color: 'default', label: status };
        return <Tag color={s.color}>{s.label}</Tag>;
      },
    },
    {
      title: '联系人',
      key: 'contact',
      width: 120,
      render: (_: unknown, record: CustomerCompany) => record.contacts?.[0]?.name ?? '-',
    },
    {
      title: '联系电话',
      key: 'contact_phone',
      width: 130,
      render: (_: unknown, record: CustomerCompany) => record.contacts?.[0]?.phone ?? '-',
    },
  ];

  return (
    <>
      <section className="page-heading">
        <Title level={2}>客户企业</Title>
        <Text type="secondary">管理客户企业档案、联系人和服务记录</Text>
      </section>
      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        <Space>
          <Input
            prefix={<SearchOutlined />}
            placeholder="搜索企业名称、信用代码、联系人..."
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            style={{ width: 320 }}
            allowClear
          />
          <Select
            placeholder="行业筛选"
            value={industryFilter}
            allowClear
            onChange={(v) => setIndustryFilter(v)}
            options={industryOptions}
            style={{ width: 140 }}
          />
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateOpen(true)}>
            新增客户企业
          </Button>
        </Space>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={filtered}
          loading={loading}
          pagination={{ current: page, onChange: setPage, pageSize: 20 }}
          locale={{ emptyText: <Empty description="暂无客户企业" /> }}
        />
      </Space>

      <Modal
        title="新增客户企业"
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
            <Text>企业名称</Text>
            <Input
              value={createForm.name}
              onChange={(e) => setCreateForm({ ...createForm, name: e.target.value })}
              placeholder="请输入企业名称"
            />
          </div>
          <div>
            <Text>统一社会信用代码</Text>
            <Input
              value={createForm.unified_social_credit_code}
              onChange={(e) => setCreateForm({ ...createForm, unified_social_credit_code: e.target.value })}
              placeholder="18 位信用代码"
            />
          </div>
          <div>
            <Text>行业</Text>
            <Select
              value={createForm.industry}
              onChange={(v) => setCreateForm({ ...createForm, industry: v })}
              options={industryOptions}
              style={{ width: '100%' }}
            />
          </div>
          <div>
            <Text>规模</Text>
            <Select
              value={createForm.scale}
              onChange={(v) => setCreateForm({ ...createForm, scale: v })}
              options={[
                { value: '微型', label: '微型' },
                { value: '小型', label: '小型' },
                { value: '中型', label: '中型' },
              ]}
              style={{ width: '100%' }}
            />
          </div>
          <div>
            <Text>法人代表</Text>
            <Input
              value={createForm.legal_representative}
              onChange={(e) => setCreateForm({ ...createForm, legal_representative: e.target.value })}
              placeholder="请输入法人代表"
            />
          </div>
        </Space>
      </Modal>
    </>
  );
}
