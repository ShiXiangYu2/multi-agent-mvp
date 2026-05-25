import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Button,
  Card,
  Col,
  Descriptions,
  Empty,
  Row,
  Space,
  Spin,
  Table,
  Tag,
  Typography,
} from 'antd';
import { ArrowLeftOutlined } from '@ant-design/icons';
import { useBusinessServiceStore, type ServiceOrder } from '../stores/businessServiceStore';

const { Title, Text } = Typography;

const serviceStatusMap: Record<string, { color: string; label: string }> = {
  active: { color: 'green', label: '服务中' },
  pending: { color: 'orange', label: '待开始' },
  expired: { color: 'red', label: '已过期' },
  archived: { color: 'default', label: '已归档' },
};

const orderStatusMap: Record<string, { color: string; label: string }> = {
  in_progress: { color: 'blue', label: '进行中' },
  pending: { color: 'orange', label: '待处理' },
  completed: { color: 'green', label: '已完成' },
  cancelled: { color: 'default', label: '已取消' },
};

export default function CustomerCompanyDetail(): JSX.Element {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { selectedCustomer, selectedCustomerContacts, selectedCustomerOrders, fetchCustomerDetail } =
    useBusinessServiceStore();

  useEffect(() => {
    if (id) fetchCustomerDetail(id);
  }, [id, fetchCustomerDetail]);

  if (!selectedCustomer) {
    return (
      <Space style={{ width: '100%', justifyContent: 'center', padding: 48 }}>
        <Spin size="large" />
      </Space>
    );
  }

  const contactColumns = [
    { title: '姓名', dataIndex: 'name', key: 'name' },
    { title: '电话', dataIndex: 'phone', key: 'phone' },
    { title: '邮箱', dataIndex: 'email', key: 'email' },
    { title: '职位', dataIndex: 'role', key: 'role' },
    {
      title: '默认联系人',
      dataIndex: 'is_primary',
      key: 'is_primary',
      render: (v: boolean) => (v ? <Tag color="blue">默认</Tag> : '-'),
    },
  ];

  const orderColumns = [
    {
      title: '工单编号',
      dataIndex: 'id',
      key: 'id',
      render: (orderId: string) => (
        <Button type="link" onClick={() => navigate(`/orders/${orderId}`)}>
          {orderId.slice(0, 8)}...
        </Button>
      ),
    },
    {
      title: '服务类型',
      key: 'service_type',
      render: (_: unknown, record: ServiceOrder) => record.service_catalog?.name ?? '-',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const s = orderStatusMap[status] ?? { color: 'default', label: status };
        return <Tag color={s.color}>{s.label}</Tag>;
      },
    },
    { title: '负责人', dataIndex: 'owner_user_id', key: 'owner_user_id' },
    { title: '截止时间', dataIndex: 'due_at', key: 'due_at' },
  ];

  return (
    <>
      <section className="page-heading">
        <Space>
          <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/customers')}>
            返回
          </Button>
          <Title level={2} style={{ margin: 0 }}>
            {selectedCustomer.name}
          </Title>
          <Tag color={serviceStatusMap[selectedCustomer.business_status]?.color ?? 'default'}>
            {serviceStatusMap[selectedCustomer.business_status]?.label ?? selectedCustomer.business_status}
          </Tag>
        </Space>
      </section>

      <Row gutter={[16, 16]}>
        <Col span={24}>
          <Card title="企业信息">
            <Descriptions column={3} size="small">
              <Descriptions.Item label="统一社会信用代码">
                {selectedCustomer.unified_social_credit_code}
              </Descriptions.Item>
              <Descriptions.Item label="行业">{selectedCustomer.industry}</Descriptions.Item>
              <Descriptions.Item label="规模">{selectedCustomer.scale}</Descriptions.Item>
              <Descriptions.Item label="法人代表">{selectedCustomer.legal_representative || '-'}</Descriptions.Item>
              <Descriptions.Item label="注册地址">{selectedCustomer.registered_address || '-'}</Descriptions.Item>
              <Descriptions.Item label="创建时间">{selectedCustomer.created_at}</Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>

        <Col span={24}>
          <Card title="联系人">
            <Table
              rowKey="id"
              columns={contactColumns}
              dataSource={selectedCustomerContacts}
              pagination={false}
              locale={{ emptyText: <Empty description="暂无联系人" /> }}
            />
          </Card>
        </Col>

        <Col span={24}>
          <Card title="历史工单">
            <Table
              rowKey="id"
              columns={orderColumns}
              dataSource={selectedCustomerOrders}
              pagination={{ pageSize: 10 }}
              locale={{ emptyText: <Empty description="暂无工单记录" /> }}
            />
          </Card>
        </Col>
      </Row>
    </>
  );
}
