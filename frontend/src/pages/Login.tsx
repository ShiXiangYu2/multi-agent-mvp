import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button, Card, Input, message, Space, Typography } from 'antd';

const { Title, Text, Paragraph } = Typography;

export default function Login(): JSX.Element {
  const navigate = useNavigate();
  const [token, setToken] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleLogin(): Promise<void> {
    if (!token.trim()) {
      message.error('请输入 API Token');
      return;
    }
    setLoading(true);
    try {
      const resp = await fetch('/api/v1/agents', {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (resp.status === 401) {
        message.error('Token 无效');
        return;
      }
      localStorage.setItem('platform_token', token);
      message.success('登录成功');
      navigate('/');
    } catch {
      message.error('网络错误，请稍后重试');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#f8fafc',
      }}
    >
      <Card style={{ width: 420 }}>
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          <Title level={3} style={{ textAlign: 'center', margin: 0 }}>
            企服 AI 工作台
          </Title>
          <Text type="secondary" style={{ textAlign: 'center', display: 'block' }}>
            请输入平台 API Token 登录
          </Text>
          <Input.Password
            placeholder="API Token"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            onPressEnter={handleLogin}
          />
          <Button type="primary" block loading={loading} onClick={handleLogin}>
            登录
          </Button>
          <Paragraph type="secondary" style={{ fontSize: 12, margin: 0, textAlign: 'center' }}>
            Token 可在项目根目录 <code>.env</code> 文件中查看
          </Paragraph>
        </Space>
      </Card>
    </div>
  );
}
