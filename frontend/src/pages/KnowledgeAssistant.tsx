import { useState } from 'react';
import {
  Button,
  Card,
  Col,
  Divider,
  Empty,
  Input,
  List,
  Row,
  Space,
  Tag,
  Typography,
} from 'antd';
import {
  CommentOutlined,
  QuestionCircleOutlined,
  SendOutlined,
  WarningOutlined,
} from '@ant-design/icons';

const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;

interface QAMessage {
  role: 'user' | 'assistant';
  content: string;
  sources?: string[];
}

interface Suggestion {
  question: string;
  category: string;
}

const suggestions: Suggestion[] = [
  { question: '工商注册需要哪些材料？', category: '材料要求' },
  { question: '代理记账的报价口径是什么？', category: '报价口径' },
  { question: '食品经营许可证办理流程', category: '办理流程' },
  { question: '商标注册的常见问题', category: 'SOP' },
];

const initialMessages: QAMessage[] = [
  {
    role: 'assistant',
    content:
      '你好！我是 AI 企服知识助手。你可以向我查询 SOP、材料要求、办理流程和报价口径。回答将标注来源引用，重要口径建议人工复核确认。',
  },
];

export default function KnowledgeAssistant(): JSX.Element {
  const [messages, setMessages] = useState<QAMessage[]>(initialMessages);
  const [input, setInput] = useState('');

  function createAssistantReply(question: string): QAMessage {
    // Simulated response — real RAG integration connects here
    const normalized = question.trim().toLowerCase();
    if (normalized.includes('材料')) {
      return {
        role: 'assistant',
        content:
          '根据当前服务目录 SOP，工商注册通常需要以下材料：1）营业执照副本复印件；2）法人身份证原件及复印件；3）注册地址证明（租赁合同或房产证复印件）；4）公司章程。\n\n具体材料清单可能因地区和经营范围有所不同，建议以实际材料清单为准。',
        sources: ['工商注册 SOP v2.1', '南京地区材料要求 2026'],
      };
    }
    if (normalized.includes('报价') || normalized.includes('口径')) {
      return {
        role: 'assistant',
        content:
          '代理记账报税的报价口径如下：\n- 小规模纳税人：200-300 元/月\n- 一般纳税人：400-600 元/月\n- 含税务筹划：在此基础上加 200-300 元/月\n\n具体报价需根据客户票据量、行业复杂度等综合评估。',
        sources: ['代理记账报价口径 v1.3'],
      };
    }
    return {
      role: 'assistant',
      content:
        '我已收到您的问题。为确保准确，请补充更具体的服务类型（工商注册/代理记账/资质许可/知识产权/变更注销）或相关业务场景。\n\n您也可以从下方快捷问题中选择。',
    };
  }

  function handleSend(question?: string) {
    const content = (question || input).trim();
    if (!content) return;
    const reply = createAssistantReply(content);
    setMessages((prev) => [
      ...prev,
      { role: 'user', content },
      reply,
    ]);
    if (!question) setInput('');
  }

  return (
    <>
      <section className="page-heading">
        <Title level={2}>AI 企服知识助手</Title>
        <Text type="secondary">
          查询 SOP、材料要求、办理流程和报价口径。回答基于 RAG 知识库，重要信息请人工复核。
        </Text>
      </section>

      <Row gutter={[16, 16]}>
        <Col span={16}>
          <Card
            title={
              <Space>
                <CommentOutlined />
                <span>知识问答</span>
              </Space>
            }
            className="chat-panel"
          >
            <div className="message-list" style={{ maxHeight: 480, overflow: 'auto', marginBottom: 16 }}>
              {messages.map((msg, idx) => (
                <div
                  key={idx}
                  style={{
                    display: 'flex',
                    justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                    marginBottom: 12,
                  }}
                >
                  <div
                    style={{
                      maxWidth: '80%',
                      padding: '8px 12px',
                      borderRadius: 8,
                      background: msg.role === 'user' ? '#2563EB' : '#F1F5F9',
                      color: msg.role === 'user' ? '#fff' : '#1E293B',
                    }}
                  >
                    <Paragraph style={{ margin: 0, color: 'inherit' }}>{msg.content}</Paragraph>
                    {msg.sources && msg.sources.length > 0 && (
                      <div style={{ marginTop: 8 }}>
                        <Text style={{ color: msg.role === 'user' ? '#fff' : '#64748B', fontSize: 12 }}>
                          来源: {msg.sources.join(', ')}
                        </Text>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
            <Divider style={{ margin: '12px 0' }} />
            <Space.Compact style={{ width: '100%' }}>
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
                placeholder="输入 SOP、材料要求、办理流程或报价口径问题..."
              />
              <Button type="primary" icon={<SendOutlined />} onClick={() => handleSend()}>
                发送
              </Button>
            </Space.Compact>
          </Card>
        </Col>

        <Col span={8}>
          <Card
            title={
              <Space>
                <QuestionCircleOutlined />
                <span>快捷问题</span>
              </Space>
            }
            style={{ marginBottom: 16 }}
          >
            <List
              dataSource={suggestions}
              renderItem={(item) => (
                <List.Item
                  onClick={() => handleSend(item.question)}
                  style={{ cursor: 'pointer' }}
                >
                  <Space>
                    <Tag color="blue">{item.category}</Tag>
                    <Text>{item.question}</Text>
                  </Space>
                </List.Item>
              )}
            />
          </Card>

          <Card
            title={
              <Space>
                <WarningOutlined />
                <span>使用边界</span>
              </Space>
            }
          >
            <Space direction="vertical" size={8}>
              <Text type="secondary">✅ 可查询：SOP、材料要求、报价口径、办理流程</Text>
              <Text type="secondary">⚠️ 建议人工复核：重要报价、特殊政策、法律条款</Text>
              <Text type="secondary">❌ 不可输出：税务结论、法律意见、审批结果承诺</Text>
            </Space>
          </Card>
        </Col>
      </Row>
    </>
  );
}
