import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Button,
  Empty,
  Space,
  Table,
  Tag,
  Typography,
} from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { apiClient } from '../api/client';
import { useAgentStore } from '../stores/agentStore';

const { Title, Text } = Typography;

interface AgentRow {
  id: string;
  name: string;
  role_description: string;
  status: string;
  model_profile_id: string | null;
  created_at: string;
}

export default function AgentList(): JSX.Element {
  const navigate = useNavigate();
  const { agents, setAgents, loading, setLoading } = useAgentStore();
  const [page, setPage] = useState(1);

  useEffect(() => {
    async function fetchAgents() {
      setLoading(true);
      try {
        const data = await apiClient.get('agents?page=1&page_size=20').json<AgentRow[]>();
        setAgents(data);
      } catch {
        setAgents([]);
      } finally {
        setLoading(false);
      }
    }
    fetchAgents();
  }, [page, setAgents, setLoading]);

  const columns = [
    { title: '名称', dataIndex: 'name', key: 'name' },
    { title: '角色描述', dataIndex: 'role_description', key: 'role_description', ellipsis: true },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={status === 'active' ? 'green' : status === 'error' ? 'red' : 'default'}>
          {status}
        </Tag>
      ),
    },
    { title: '模型', dataIndex: 'model_profile_id', key: 'model', render: (v: string | null) => v || '-' },
    {
      title: '操作',
      key: 'action',
      render: (_: unknown, record: AgentRow) => (
        <Space>
          <Button type="link" onClick={() => navigate(`/agents/${record.id}/chat`)}>
            对话
          </Button>
          <Button type="link" onClick={() => navigate(`/agents/${record.id}/edit`)}>
            编辑
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <>
      <section className="page-heading">
        <Title level={2}>Agent 管理</Title>
        <Text type="secondary">管理数字专员 Agent 的配置与状态</Text>
      </section>
      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => navigate('/agents/create')}>
          创建 Agent
        </Button>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={agents}
          loading={loading}
          pagination={{ current: page, onChange: setPage, pageSize: 20 }}
          locale={{ emptyText: <Empty description="暂无 Agent" /> }}
        />
      </Space>
    </>
  );
}
