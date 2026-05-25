import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Button, Card, Form, Input, message, Select, Space, Typography } from 'antd';
import { apiClient } from '../api/client';

const { Title } = Typography;
const { TextArea } = Input;

interface AgentPayload {
  name: string;
  role_description: string;
  system_prompt?: string;
  status?: string;
}

export default function AgentForm(): JSX.Element {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [form] = Form.useForm<AgentPayload>();
  const [loading, setLoading] = useState(false);
  const isEdit = !!id;

  useEffect(() => {
    if (isEdit) {
      apiClient
        .get(`agents/${id}`)
        .json<AgentPayload & { id: string }>()
        .then((data) => form.setFieldsValue(data))
        .catch(() => message.error('加载 Agent 失败'));
    }
  }, [id, isEdit, form]);

  async function handleSubmit(values: AgentPayload): Promise<void> {
    setLoading(true);
    try {
      if (isEdit) {
        await apiClient.put(`agents/${id}`, { json: values });
        message.success('更新成功');
      } else {
        await apiClient.post('agents', { json: values });
        message.success('创建成功');
      }
      navigate('/agents');
    } catch {
      message.error('保存失败');
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <section className="page-heading">
        <Title level={2}>{isEdit ? '编辑 Agent' : '创建 Agent'}</Title>
      </section>
      <Card style={{ maxWidth: 720 }}>
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            label="名称"
            name="name"
            rules={[{ required: true, message: '请输入 Agent 名称' }]}
          >
            <Input placeholder="企服知识助手" />
          </Form.Item>
          <Form.Item
            label="角色描述"
            name="role_description"
            rules={[{ required: true, message: '请输入角色描述' }]}
          >
            <TextArea rows={3} placeholder="回答 SOP 和材料要求问题" />
          </Form.Item>
          <Form.Item label="系统提示词" name="system_prompt">
            <TextArea rows={4} placeholder="必须引用来源" />
          </Form.Item>
          {isEdit && (
            <Form.Item label="状态" name="status">
              <Select
                options={[
                  { label: 'created', value: 'created' },
                  { label: 'idle', value: 'idle' },
                  { label: 'active', value: 'active' },
                  { label: 'error', value: 'error' },
                ]}
              />
            </Form.Item>
          )}
          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={loading}>
                保存
              </Button>
              <Button onClick={() => navigate('/agents')}>取消</Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </>
  );
}
