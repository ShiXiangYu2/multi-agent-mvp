import {
  ApiOutlined,
  AuditOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  CommentOutlined,
  FileSearchOutlined,
  RobotOutlined,
  SendOutlined,
  TeamOutlined,
} from '@ant-design/icons';
import {
  Button,
  Card,
  Col,
  Divider,
  Input,
  Layout,
  List,
  Row,
  Space,
  Tag,
  Timeline,
  Typography,
} from 'antd';
import { useMemo, useState } from 'react';

const { Header, Sider, Content } = Layout;
const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;

type ViewKey = 'workbench' | 'customers' | 'orders' | 'materials' | 'chat' | 'agents' | 'knowledge';

interface NavigationItem {
  key: ViewKey;
  label: string;
  icon: JSX.Element;
}

interface AgentCard {
  key: string;
  name: string;
  runner: string;
  responsibility: string;
  review: string;
  status: 'Ready' | 'Next';
}

interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

const navigationItems: NavigationItem[] = [
  { key: 'workbench', label: '工作台', icon: <ApiOutlined /> },
  { key: 'customers', label: '客户企业', icon: <TeamOutlined /> },
  { key: 'orders', label: '服务工单', icon: <ClockCircleOutlined /> },
  { key: 'materials', label: '材料预审', icon: <FileSearchOutlined /> },
  { key: 'chat', label: 'AI Chat', icon: <CommentOutlined /> },
  { key: 'agents', label: 'Agent 智能体', icon: <RobotOutlined /> },
  { key: 'knowledge', label: '知识助手', icon: <AuditOutlined /> },
];

const agentCards: AgentCard[] = [
  {
    key: 'business_knowledge_assistant',
    name: '企服知识助手',
    runner: 'Hermes',
    responsibility: '回答 SOP、材料要求、报价口径和办理流程问题。',
    review: '一般问答可直接辅助内部人员，重要口径需人工复核。',
    status: 'Ready',
  },
  {
    key: 'material_pre_review_specialist',
    name: '材料预审专员',
    runner: 'Hermes',
    responsibility: '识别材料缺失、过期、格式异常，生成预审建议。',
    review: '预审结果必须标记为 AI 建议，并等待人工确认。',
    status: 'Ready',
  },
  {
    key: 'customer_followup_specialist',
    name: '客户跟进专员',
    runner: 'Hermes',
    responsibility: '起草补材料提醒、进度同步和月报解释口径。',
    review: '对外发送前由交付人员确认。',
    status: 'Next',
  },
];

const initialMessages: ChatMessage[] = [
  {
    role: 'assistant',
    content:
      '我是企服协同 AI 助手。当前界面已接入 Agent/Hermes 运行时可视化；真实 SSE 对话会在 Pipeline 与 RAG Session 完成后接入。',
  },
];

function createAssistantReply(question: string): string {
  const normalizedQuestion = question.trim();
  if (!normalizedQuestion) {
    return '请输入客户、工单、材料或 SOP 相关问题。';
  }
  return `已收到问题："${normalizedQuestion}"。当前可先按企服知识助手流程给出草稿：先识别服务线，再核对材料清单、办理节点和人审边界。税务结论、法律意见、付款承诺和政府最终提交必须由人工确认。`;
}

export default function Workbench(): JSX.Element {
  const [activeView, setActiveView] = useState<ViewKey>('workbench');
  const [chatInput, setChatInput] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>(initialMessages);

  const activeTitle = useMemo(
    () => navigationItems.find((item) => item.key === activeView)?.label ?? '工作台',
    [activeView]
  );

  function handleSendMessage(): void {
    const content = chatInput.trim();
    if (!content) {
      return;
    }
    setMessages((current) => [
      ...current,
      { role: 'user', content },
      { role: 'assistant', content: createAssistantReply(content) },
    ]);
    setChatInput('');
  }

  return (
    <Layout className="app-shell">
      <Sider width={248} className="app-sider">
        <div className="brand">企服 AI 工作台</div>
        <nav aria-label="主导航">
          {navigationItems.map((item) => (
            <button
              className={item.key === activeView ? 'nav-item active' : 'nav-item'}
              key={item.key}
              type="button"
              onClick={() => setActiveView(item.key)}
            >
              {item.icon}
              <span>{item.label}</span>
            </button>
          ))}
        </nav>
        <div className="sider-status">
          <span className="status-dot" />
          Hermes Runner ready
        </div>
      </Sider>
      <Layout>
        <Header className="app-header">
          <Space>
            <Tag color="blue">v2.2</Tag>
            <Text strong>{activeTitle}</Text>
          </Space>
          <Space>
            <Tag color="purple">Default Runner: Hermes</Tag>
            <Button type="primary" icon={<CheckCircleOutlined />}>
              自动门禁已开启
            </Button>
          </Space>
        </Header>
        <Content className="app-content">
          {activeView === 'workbench' && <WorkbenchView />}
          {activeView === 'chat' && (
            <ChatView
              chatInput={chatInput}
              messages={messages}
              onChangeInput={setChatInput}
              onSendMessage={handleSendMessage}
            />
          )}
          {activeView === 'agents' && <AgentsView />}
          {activeView === 'materials' && <MaterialsView />}
          {activeView === 'knowledge' && <KnowledgeView />}
          {activeView === 'customers' && <PlaceholderView title="客户企业" />}
          {activeView === 'orders' && <PlaceholderView title="服务工单" />}
        </Content>
      </Layout>
    </Layout>
  );
}

function WorkbenchView(): JSX.Element {
  return (
    <>
      <section className="page-heading">
        <Title level={2}>中小微企业服务协同 AI SaaS</Title>
        <Text type="secondary">
          先服务内部交付团队：客户企业、服务工单、材料预审、AI Chat 和知识助手统一在一个操作工作台中。
        </Text>
      </section>
      <Row gutter={[16, 16]}>
        <Col span={8}>
          <MetricCard label="进行中工单" value="18" tone="blue" />
        </Col>
        <Col span={8}>
          <MetricCard label="待补材料" value="9" tone="orange" />
        </Col>
        <Col span={8}>
          <MetricCard label="AI 预审建议" value="24" tone="green" />
        </Col>
      </Row>
      <Row gutter={[16, 16]} className="section-row">
        <Col span={14}>
          <Card title="今日协同流">
            <Timeline
              items={[
                { color: 'blue', children: '09:20 工商注册工单生成材料清单' },
                { color: 'orange', children: '10:05 材料预审发现营业地址证明缺失' },
                { color: 'green', children: '11:30 知识助手返回代理记账报价口径引用' },
              ]}
            />
          </Card>
        </Col>
        <Col span={10}>
          <Card title="AI 边界">
            <List
              dataSource={[
                '可生成材料清单、摘要、补材料话术和 SOP 问答。',
                '税务结论、法律意见、付款承诺必须人工确认。',
                '政府/平台最终提交不得由 AI 自动完成。',
              ]}
              renderItem={(item) => <List.Item>{item}</List.Item>}
            />
          </Card>
        </Col>
      </Row>
    </>
  );
}

function ChatView(props: {
  chatInput: string;
  messages: ChatMessage[];
  onChangeInput: (value: string) => void;
  onSendMessage: () => void;
}): JSX.Element {
  return (
    <div className="chat-layout">
      <Card className="chat-panel" title="企服协同 AI Chat">
        <div className="message-list">
          {props.messages.map((message, index) => (
            <div className={`message ${message.role}`} key={`${message.role}-${index}`}>
              <Text strong>{message.role === 'assistant' ? 'AI 助手' : '你'}</Text>
              <Paragraph>{message.content}</Paragraph>
            </div>
          ))}
        </div>
        <Divider />
        <Space.Compact className="chat-input">
          <TextArea
            autoSize={{ minRows: 2, maxRows: 4 }}
            value={props.chatInput}
            onChange={(event) => props.onChangeInput(event.target.value)}
            onPressEnter={(event) => {
              if (!event.shiftKey) {
                event.preventDefault();
                props.onSendMessage();
              }
            }}
            placeholder="询问材料要求、工单进度、代理记账报价口径或 SOP..."
          />
          <Button type="primary" icon={<SendOutlined />} onClick={props.onSendMessage}>
            发送
          </Button>
        </Space.Compact>
      </Card>
      <Card title="接入状态" className="runtime-card">
        <Space direction="vertical" size={12}>
          <Tag color="purple">Runner: Hermes</Tag>
          <Text>当前已存在 Hermes Runner/Adapter，后续通过 Pipeline 和 SSE 接入真实流式对话。</Text>
          <Text type="secondary">
            下一步：Agent ORM → Orchestrator → PipelineScheduler → RAG 引用注入 → Chat SSE。
          </Text>
        </Space>
      </Card>
    </div>
  );
}

function AgentsView(): JSX.Element {
  return (
    <>
      <section className="page-heading">
        <Title level={2}>Agent 智能体中心</Title>
        <Text type="secondary">
          平台里有 Agent。当前默认执行后端是 Hermes，Agent / Pipeline / RAG 是内部执行基础设施。
        </Text>
      </section>
      <Row gutter={[16, 16]}>
        {agentCards.map((agent) => (
          <Col span={8} key={agent.key}>
            <Card className="agent-card" title={agent.name}>
              <Space direction="vertical" size={12}>
                <Space>
                  <Tag color="purple">Runner: {agent.runner}</Tag>
                  <Tag color={agent.status === 'Ready' ? 'green' : 'orange'}>{agent.status}</Tag>
                </Space>
                <Text>{agent.responsibility}</Text>
                <Text type="secondary">{agent.review}</Text>
              </Space>
            </Card>
          </Col>
        ))}
      </Row>
    </>
  );
}

function MaterialsView(): JSX.Element {
  return (
    <Card title="材料预审">
      <List
        dataSource={[
          '营业执照扫描件：格式正常，待人工确认。',
          '法人身份证：有效期需复核。',
          '注册地址证明：缺失，建议向客户发送补材料提醒。',
        ]}
        renderItem={(item) => (
          <List.Item>
            <Space>
              <FileSearchOutlined />
              <Text>{item}</Text>
            </Space>
          </List.Item>
        )}
      />
    </Card>
  );
}

function KnowledgeView(): JSX.Element {
  return (
    <Card title="企服知识助手">
      <Paragraph>
        知识助手用于查询 SOP、材料要求、办理流程和报价口径。RAG 检索和来源引用将在 Foundation RAG
        Session 完成后接入。
      </Paragraph>
      <Tag color="blue">SOP</Tag>
      <Tag color="green">材料要求</Tag>
      <Tag color="orange">报价口径</Tag>
    </Card>
  );
}

function PlaceholderView(props: { title: string }): JSX.Element {
  return (
    <Card title={props.title}>
      <Text type="secondary">该模块已进入 v2.2 主线任务队列，待对应后端模型和 API 完成后接入真实数据。</Text>
    </Card>
  );
}

function MetricCard(props: { label: string; value: string; tone: 'blue' | 'orange' | 'green' }): JSX.Element {
  return (
    <Card className={`metric-card ${props.tone}`}>
      <Text type="secondary">{props.label}</Text>
      <Title level={2}>{props.value}</Title>
    </Card>
  );
}
