import { useState } from 'react';
import {
  Button,
  Card,
  Input,
  message,
  Space,
  Tabs,
  Typography,
} from 'antd';

const { Title } = Typography;

export default function Settings(): JSX.Element {
  const [token, setToken] = useState(localStorage.getItem('platform_token') || '');

  function handleSaveToken(): void {
    if (token.trim()) {
      localStorage.setItem('platform_token', token.trim());
      message.success('Token 已保存');
    }
  }

  function handleResetToken(): void {
    localStorage.removeItem('platform_token');
    setToken('');
    message.success('Token 已清除');
    window.location.reload();
  }

  return (
    <>
      <section className="page-heading">
        <Title level={2}>设置</Title>
      </section>
      <Card>
        <Tabs
          items={[
            {
              key: 'token',
              label: 'API Token',
              children: (
                <Space direction="vertical" size="middle" style={{ width: '100%' }}>
                  <Input.Password
                    placeholder="输入平台 API Token"
                    value={token}
                    onChange={(e) => setToken(e.target.value)}
                  />
                  <Space>
                    <Button type="primary" onClick={handleSaveToken}>
                      保存 Token
                    </Button>
                    <Button danger onClick={handleResetToken}>
                      清除 Token
                    </Button>
                  </Space>
                </Space>
              ),
            },
            {
              key: 'about',
              label: '关于',
              children: (
                <Space direction="vertical">
                  <Title level={4}>中小微企业服务协同 AI SaaS</Title>
                  <p>版本: v2.2</p>
                  <p>构建: Sprint 1 Foundation</p>
                </Space>
              ),
            },
          ]}
        />
      </Card>
    </>
  );
}
