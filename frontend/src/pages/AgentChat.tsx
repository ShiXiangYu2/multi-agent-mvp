import { useEffect, useRef, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  Button,
  Card,
  Divider,
  Input,
  Space,
  Tag,
  Typography,
} from 'antd';
import { SendOutlined } from '@ant-design/icons';
import { apiClient } from '../api/client';
import { useChatStore } from '../stores/chatStore';

const { Title, Text } = Typography;
const { TextArea } = Input;

interface AgentDetail {
  id: string;
  name: string;
  status: string;
  model_profile_id: string | null;
}

export default function AgentChat(): JSX.Element {
  const { id } = useParams<{ id: string }>();
  const [agent, setAgent] = useState<AgentDetail | null>(null);
  const [input, setInput] = useState('');
  const { messages, addMessage, updateLastMessage, isStreaming, setIsStreaming } = useChatStore();
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    if (!id) return;
    apiClient
      .get(`agents/${id}`)
      .json<AgentDetail>()
      .then(setAgent)
      .catch(() => setAgent(null));
  }, [id]);

  async function handleSend(): Promise<void> {
    if (!id || !input.trim() || isStreaming) return;
    const content = input.trim();
    setInput('');
    addMessage({ id: `u-${Date.now()}`, role: 'user', content });
    addMessage({ id: `a-${Date.now()}`, role: 'assistant', content: '' });
    setIsStreaming(true);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const resp = await fetch(`/api/v1/agents/${id}/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('platform_token') || ''}`,
        },
        body: JSON.stringify({ message: content }),
        signal: controller.signal,
      });

      if (!resp.body) {
        updateLastMessage('（无响应体）');
        setIsStreaming(false);
        return;
      }

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';
        for (const line of lines) {
          const trimmed = line.trim();
          if (!trimmed.startsWith('data:')) continue;
          const data = trimmed.replace(/^data:\s*/, '');
          try {
            const event = JSON.parse(data);
            if (event.type === 'token' && event.content) {
              updateLastMessage((prev) => prev + event.content);
            } else if (event.type === 'done') {
              setIsStreaming(false);
            } else if (event.type === 'error') {
              updateLastMessage((prev) => prev + '\n[错误]' + (event.content || ''));
              setIsStreaming(false);
            }
          } catch {
            // ignore malformed json
          }
        }
      }
    } catch {
      updateLastMessage('请求失败，请重试');
    } finally {
      setIsStreaming(false);
      abortRef.current = null;
    }
  }

  return (
    <>
      <section className="page-heading">
        <Space>
          <Title level={2}>{agent?.name || '对话'}</Title>
          {agent && (
            <Tag color={agent.status === 'active' ? 'green' : 'default'}>{agent.status}</Tag>
          )}
        </Space>
      </section>
      <div className="chat-layout">
        <Card className="chat-panel" title="对话">
          <div className="message-list">
            {messages.map((msg) => (
              <div key={msg.id} className={`message ${msg.role}`}>
                <Text strong>{msg.role === 'assistant' ? 'AI 助手' : '你'}</Text>
                <Text style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</Text>
              </div>
            ))}
          </div>
          <Divider />
          <Space.Compact className="chat-input">
            <TextArea
              autoSize={{ minRows: 2, maxRows: 4 }}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onPressEnter={(e) => {
                if (!e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="输入消息..."
            />
            <Button type="primary" icon={<SendOutlined />} loading={isStreaming} onClick={handleSend}>
              发送
            </Button>
          </Space.Compact>
        </Card>
        <Card title="状态" className="runtime-card">
          <Space direction="vertical">
            <Tag color="purple">Runner: Hermes</Tag>
            <Text>SSE 流式对话已接入</Text>
          </Space>
        </Card>
      </div>
    </>
  );
}
