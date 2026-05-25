# 前端实现计划 / Frontend Implementation Plan (v2.0)

> 关联 Spec：`specs/v2.0-foundation.md` (F08) + `specs/v2.0-ui-ux-design.md`
> 关联 UI/UX：`ui-ux-design.md` v2.0 (AI-Native UI + Real-Time Monitoring)
> 关联架构：`architecture-design.md` v2.0 (3-Phase Pipeline + SSE v2 + AgentPool 并发隔离 + 背压机制)
> 版本：v2.0 | 生成日期：2026-05-21

---

## 1. 前端架构概览

### 1.1 技术栈

| 层 | 选型 | 理由 |
|---|------|------|
| 框架 | React 18 + TypeScript (strict) | 类型安全，生态成熟 |
| 构建工具 | Vite 5 | HMR 极快，原生 ESM |
| UI 库 | Ant Design 5 + AI-Native CSS Variables | 企业级组件 + AI-Native 风格扩展 |
| 路由 | React Router v6 | 嵌套路由，loader/action 模式 |
| 状态管理 | Zustand v4 | 轻量（< 1KB），无 boilerplate，支持 middleware |
| 服务端状态 | @tanstack/react-query v5 | API 缓存/重试/竞态管理 |
| HTTP 客户端 | ky (基于 fetch) | 轻量，原生支持 ReadableStream |
| SSE 解析 | 自定义 `SSESessionParser` 类 | 处理跨 chunk 边界截断 |
| SSE 渲染节流 | 200ms / 50 Token 批量渲染 | 避免 react-markdown 每 Token 重解析的 O(n²) |
| DAG 画布 | React Flow (xyflow) v12 | Sprint 2 引入，Sprint 1 仅安装依赖 |
| 测试 | Vitest + React Testing Library | 与 Vite 深度集成 |
| Lint | ESLint + Prettier | 代码规范 |
| 包管理 | npm | 兼容性最好 |

### 1.2 核心架构决策

| # | 决策 | 选择 | 理由 |
|---|------|------|------|
| 1 | **设计语言** | AI-Native UI (Primary) + Flat Design (Foundation) + Real-Time Monitoring (辅助) | UI/UX Pro Max v2.5 推荐：极简 Chrome + 流式交互 + 实时状态 |
| 2 | **CSS 方案** | Ant Design 5 token 系统 + CSS 变量 (AI-Native 扩展) + CSS Modules | Ant Design token 满足 95% 样式需求，CSS 变量承载 AI-Native 特有样式 |
| 3 | **色彩体系** | #2563EB (信任蓝主色) + #6366F1 (AI 紫标识) + #F97316 (橙色 CTA) | SaaS General 色板 + AI-Native UI 紫色扩展 |
| 4 | **字体体系** | Plus Jakarta Sans (主 UI) + JetBrains Mono (代码/数据) | UI/UX Pro Max 推荐：单族系简洁 + 代码字体专业 |
| 5 | **SSE 消费** | `ky.post` + `ReadableStream` + `SSESessionParser` 类 | 对话 API 是 POST，EventSource 不支持；Parser 处理跨 chunk 截断 |
| 6 | **SSE 渲染** | 200ms 节流 + 每 50 Token 强制渲染 | 避免 react-markdown 每 Token 全文重解析的 O(n²) 问题 |
| 7 | **SSE 取消** | AbortController + useEffect cleanup | 组件卸载时自动取消 fetch，避免内存泄漏 |
| 8 | **SSE 重连** | event_id + last_event_id + 3 次自动重试 | SSE v2 协议内置支持断线重连 |
| 9 | **状态管理** | Zustand (客户端) + React Query (服务端) | React Query 管理 API 缓存/重试，Zustand 管理 UI 状态/SSE 连接 |
| 10 | **表单方案** | Ant Design Form rules (即时) + Zod schema (提交前兜底) | Zod schema 与后端 Pydantic 对照，前后端同认知 |
| 11 | **Agent 状态** | PoolKey(agent_id, conversation_id) — 5 状态 + 脉冲动画 | 与 AgentPool v2.0 并发隔离对齐 |

### 1.3 设计风格来源（UI/UX Pro Max v2.5）

```
风格: AI-Native UI (Primary) — 极简 Chrome + 流式文本 + 打字指示器 + 紫色 AI 标识
     + Flat Design (Foundation) — 零阴影、清洁线条、Fast Loading
     + Real-Time Monitoring (辅助) — 状态脉冲、实时指标、连接标识

色板: SaaS General (#2563EB blue) + AI Purple (#6366F1) + B2B Neutral (#F8FAFC bg)
字体: Plus Jakarta Sans (headings/body) + JetBrains Mono (code/data)
动效: 150-300ms 微交互 + 流式文本 15-30ms/token + 脉冲动画 1.5-2s
核心理念: 从 AI 交互的瞬时性和不确定性出发设计 UI
```

---

## 2. 组件树

```
<App>
  <ConfigProvider theme={antdTheme}>              // Ant Design 5 主题
    <RouterProvider>
      <AuthGuard>                                  // 全局 Bearer Token 校验
        <AppLayout>                                // 侧边栏 (240px) + 顶栏 (56px) + 内容区
          |
          ├── <DashboardPage>                      // P01: 首页
          │     ├── <KpiCard />                    // 统计卡片（色条 + 数值 + 趋势箭头）
          │     ├── <ChartWidget />                // 图表（饼图/面积图/柱状图）
          │     └── <RecentConversations />        // 最近对话记录
          |
          ├── <AgentListPage>                      // P02: Agent 列表
          │     ├── <AgentFilterBar />             // 搜索/状态筛选/模型筛选
          │     ├── <AgentStatusBar />             // 统计条（在线/离线/错误/暂停计数）
          │     ├── <AgentTable>                   // Agent 表格
          │     │     ├── <AgentStatus />          // 状态指示器（脉冲圆点 + 文字）
          │     │     └── <AgentActions />         // 操作菜单
          │     └── <BatchActionBar />             // 批量操作浮动栏
          |
          ├── <AgentFormPage>                      // P03: 创建/编辑 Agent
          │     ├── <FormSteps />                  // 三步步骤条
          │     ├── <AgentBasicForm />             // 名称/角色描述/系统 Prompt
          │     ├── <ModelConfigForm />            // 模型 + 参数配置
          │     │     └── <HermesConfigPanel />    // L3 高级配置（Collapse 折叠）
          │     ├── <KnowledgeBinder />            // 知识库绑定
          │     └── <ChannelBinder />              // 渠道绑定
          |
          ├── <AgentDetailPage>                    // P04: Agent 详情
          │     ├── <AgentInfoPanel />             // Agent 配置信息
          │     ├── <ConversationHistory />        // 历史会话侧栏 (260px)
          │     └── <ChatPanel />                  // 对话面板
          │           ├── <MessageList />
          │           ├── <MessageBubble />        // 消息气泡
          │           │     ├── <TypingIndicator /> // 3-dot 脉冲（紫色）
          │           │     ├── <StreamingText />  // 流式文本 + 光标
          │           │     ├── <CitationPopover /> // 引用来源 Hover 卡片
          │           │     └── <FeedbackButtons /> // [👍][👎]
          │           ├── <ConfidenceBanner />     // 置信度提示条
          │           ├── <ToolCallNotification /> // 工具调用通知
          │           └── <ChatInput />            // 输入框
          │                 └── <ConnectionStatus /> // "已连接 ●" 指示器
          |
          ├── <KnowledgeBaseListPage>               // P05: 知识库列表
          │     ├── <KnowledgeCardGrid />           // 卡片网格
          │     └── <KnowledgeListView />           // 列表视图（Segmented 切换）
          |
          ├── <KnowledgeBaseDetailPage>             // P06: 知识库详情
          │     ├── <DocumentTree />                // 左侧文档树 (260px)
          │     ├── <DocumentTable />               // 文档列表
          │     ├── <DocumentUploader />            // 拖拽上传
          │     ├── <DocumentStatusBadge />         // 状态徽标
          │     └── <RetrievalTestPanel />          // 检索测试面板（可折叠）
          |
          ├── <SettingsPage>                        // P07: 系统设置
          │     ├── <GeneralSettings />             // 通用设置
          │     ├── <ModelProfileList />            // 模型配置列表
          │     ├── <ToolsetConfig />               // 工具集配置
          │     ├── <ChannelConfig />               // 渠道绑定
          │     └── <ApiKeyManager />               // API 密钥管理
          |
          ├── <AuditLogPage>                        // P08: 审计日志
          │     └── <AuditLogTable />               // 日志表格
          |
          └── <LoginPage />                         // 登录页（blank 布局）
        </AppLayout>
      </AuthGuard>
    </RouterProvider>
  </ConfigProvider>
</App>
```

---

## 3. 文件结构

```
frontend/
├── package.json
├── vite.config.ts
├── tsconfig.json
├── tsconfig.node.json
├── nginx.conf                              # 生产部署 Nginx 配置（SSE proxy_buffering off）
├── Dockerfile                              # 多阶段构建
│
├── public/
│   └── favicon.svg
│
└── src/
    ├── main.tsx                            # React 入口（含 MSW 条件启动）
    ├── App.tsx                             # 路由 + 全局 Provider
    ├── vite-env.d.ts
    │
    ├── config/
    │   ├── index.ts                        # 全局常量
    │   └── routes.ts                       # 路由路径常量 + 懒加载配置
    │
    ├── api/
    │   ├── client.ts                       # ky 实例 + Bearer Token + 错误拦截器
    │   ├── agents.ts                       # Agent CRUD API
    │   ├── modelProfiles.ts                # ModelProfile API
    │   ├── knowledgeBases.ts               # 知识库 API
    │   ├── chat.ts                         # SSE 对话 API（stream 方法 + last_event_id）
    │   ├── auditLogs.ts                    # 审计日志 API
    │   └── types.ts                        # 请求/响应/SSE 事件类型定义
    │
    ├── stores/
    │   ├── agentStore.ts                   # Zustand: Agent 列表/当前选中
    │   ├── chatStore.ts                    # Zustand: 消息/连接/置信度/会话列表
    │   ├── kbStore.ts                      # Zustand: 知识库/文档列表
    │   └── uiStore.ts                      # Zustand: 侧边栏/全局 Loading
    │
    ├── hooks/
    │   ├── useChatStream.ts                # SSE 流式对话 hook（核心：SSESessionParser + 节流 + AbortController）
    │   ├── useAgents.ts                    # React Query: Agent 列表
    │   ├── useConversations.ts             # React Query: 会话历史列表
    │   ├── useNetworkStatus.ts             # 网络状态检测 (online/offline)
    │   └── useAuth.ts                      # Auth Token 管理
    │
    ├── theme/
    │   ├── index.ts                        # Ant Design 5 ThemeConfig
    │   └── ai-native-variables.css          # AI-Native CSS 变量（紫色标识、脉冲动画、打字指示器）
    │
    ├── components/
    │   ├── Layout/
    │   │   ├── AppLayout.tsx               # 侧边栏 + 顶栏 + 内容区
    │   │   ├── Sidebar.tsx                 # 导航菜单 + 底部 AI 状态
    │   │   └── Header.tsx                  # 面包屑/搜索/用户
    │   │
    │   ├── ai-native/                       # AI-Native 自定义组件
    │   │   ├── AgentStatus.tsx              # 状态脉冲指示器（5 状态 + 动画）
    │   │   ├── TypingIndicator.tsx          # 打字指示器 3-dot pulse
    │   │   ├── StreamingText.tsx            # 流式文本渲染 + 末尾光标
    │   │   ├── ConfidenceBanner.tsx         # 置信度提示条（滞后区间）
    │   │   ├── CitationPopover.tsx          # 引用来源弹窗
    │   │   ├── FeedbackButtons.tsx          # [👍][👎] 反馈按钮组
    │   │   ├── ConnectionStatus.tsx         # 连接状态指示器
    │   │   └── ToolCallNotification.tsx     # 工具调用通知条
    │   │
    │   ├── common/
    │   │   ├── PageHeader.tsx               # 页面标题 + 面包屑 + 操作区
    │   │   ├── ErrorBoundary.tsx            # 4 层错误边界
    │   │   ├── ErrorBanner.tsx              # 内嵌式错误提示条
    │   │   ├── PageLoading.tsx              # 页面骨架加载
    │   │   ├── EmptyState.tsx               # 空状态 + CTA
    │   │   ├── ConfirmModal.tsx             # 操作确认弹窗
    │   │   └── OfflineBanner.tsx            # 离线网络提示条
    │   │
    │   ├── agent/
    │   │   ├── AgentTable.tsx               # Agent 表格（状态脉冲 + 响应列 + 操作）
    │   │   ├── AgentFilterBar.tsx           # 搜索/多选 Tags 筛选
    │   │   ├── AgentStatusBar.tsx           # 在线/离线/错误统计条
    │   │   ├── AgentBasicForm.tsx           # 名称/角色描述/系统 Prompt
    │   │   ├── ModelConfigForm.tsx          # 模型选择 + 参数 Slider
    │   │   ├── HermesConfigPanel.tsx        # L3 高级配置（Collapse 折叠）
    │   │   ├── KnowledgeBinder.tsx          # 知识库选择器
    │   │   ├── ChannelBinder.tsx            # 渠道绑定 Checkbox 组
    │   │   └── BatchActionBar.tsx           # 批量操作浮动栏
    │   │
    │   ├── chat/
    │   │   ├── ChatPanel.tsx                # 对话面板容器
    │   │   ├── MessageList.tsx              # 消息列表（自动滚动 + 暂停逻辑）
    │   │   ├── MessageBubble.tsx            # 消息气泡（用户右/AI左/系统居中）
    │   │   ├── ChatInput.tsx               # 输入框 + 提示词建议
    │   │   └── ConversationHistory.tsx      # 历史会话侧栏
    │   │
    │   ├── knowledge/
    │   │   ├── KnowledgeCardGrid.tsx        # 知识库卡片网格
    │   │   ├── KnowledgeListView.tsx        # 知识库列表视图
    │   │   ├── DocumentTree.tsx             # 左侧文档树
    │   │   ├── DocumentTable.tsx            # 文档列表表格
    │   │   ├── DocumentUploader.tsx         # 拖拽上传组件
    │   │   ├── DocumentStatusBadge.tsx      # 处理状态徽标
    │   │   └── RetrievalTestPanel.tsx       # 检索测试面板（可折叠）
    │   │
    │   ├── dashboard/
    │   │   ├── KpiCard.tsx                  # 统计卡片（色条 + 数值 + 趋势）
    │   │   ├── ChartWidget.tsx              # 图表包裹器（Chart.js）
    │   │   └── RecentConversations.tsx      # 最近对话记录列表
    │   │
    │   ├── settings/
    │   │   ├── ModelProfileList.tsx         # 模型配置表格
    │   │   ├── ModelProfileForm.tsx         # 模型配置表单
    │   │   ├── ChannelConfig.tsx            # 渠道绑定管理
    │   │   └── ApiKeyManager.tsx            # API 密钥管理
    │   │
    │   ├── auth/
    │   │   └── AuthGuard.tsx                # 路由守卫
    │   │
    │   └── sse/
    │       └── SSESessionParser.ts          # SSE 解析器：buffer + split + feed
    │
    ├── pages/
    │   ├── DashboardPage.tsx
    │   ├── AgentListPage.tsx
    │   ├── AgentFormPage.tsx
    │   ├── AgentDetailPage.tsx
    │   ├── KnowledgeBaseListPage.tsx
    │   ├── KnowledgeBaseDetailPage.tsx
    │   ├── SettingsPage.tsx
    │   ├── AuditLogPage.tsx
    │   ├── LoginPage.tsx
    │   ├── NotFoundPage.tsx
    │   └── ForbiddenPage.tsx
    │
    ├── schemas/
    │   ├── agent.ts                         # Zod: Agent 表单 Schema
    │   ├── modelProfile.ts                  # Zod: ModelProfile Schema
    │   ├── chat.ts                          # Zod: Chat 消息 Schema
    │   └── hermesConfig.ts                  # Zod: Hermes L3 Config Schema
    │
    └── mocks/
        ├── browser.ts                       # MSW worker 启动
        ├── factories.ts                     # Faker 数据工厂
        ├── seed.ts                          # 种子数据
        └── handlers/
            ├── agents.ts
            ├── chat.ts                      # SSE 流式 mock（含所有事件类型）
            ├── knowledge.ts
            └── settings.ts
```

---

## 4. 实现顺序（6 个子阶段，按依赖排序）

### Stage F5-1: 项目骨架 + 布局（~45 分钟）

**目标**：Vite 项目初始化、路由就绪、布局可展示、主题配置完成

| 步骤 | 文件 | 验收条件 |
|------|------|---------|
| 1. `npm create vite@latest frontend -- --template react-ts` | — | Vite 模板项目 |
| 2. 安装依赖 | `package.json` | `npm run dev` 启动成功 |
| 3. 创建 Ant Design 主题配置 | `src/theme/index.ts` | 主题 token + AI-Native CSS 变量可导出 |
| 4. 创建 Layout 三组件 | `AppLayout.tsx`, `Sidebar.tsx`, `Header.tsx` | 侧边栏 240px + 底部 AI 标识 |
| 5. 配置 React Router | `App.tsx`, `config/routes.ts` | 全部路由可导航 |
| 6. 创建 API client | `api/client.ts` | ky 实例带 baseURL + auth header + 错误拦截 |
| 7. 创建 SSE 解析器基础类 | `sse/SSESessionParser.ts` | buffer + split + feed 方法 |
| 8. 创建全局错误/加载/空状态 | `common/` | 4 层 ErrorBoundary |

**`Sidebar.tsx` 导航项**：

| 路径 | 名称 | 图标 | AI 标识 |
|------|------|------|---------|
| `/` | Dashboard | AppstoreOutlined | — |
| `/agents` | Agent 管理 | RobotOutlined | ◈ AI 紫色标记 |
| `/knowledge` | 知识库 | DatabaseOutlined | — |
| `/settings` | 系统设置 | SettingOutlined | — |
| `/audit` | 审计日志 | FileTextOutlined | — |

侧边栏底部：`◈ AI Agent Platform` + `#6366F1` 状态圆点

**依赖安装清单**：

```bash
# 核心
npm install antd @ant-design/icons
npm install react-router-dom zustand @tanstack/react-query ky dayjs

# AI-Native 对话
npm install react-markdown remark-gfm react-syntax-highlighter

# 图表（Dashboard）
npm install chart.js react-chartjs-2

# 校验
npm install zod

# Mock
npm install -D msw@latest @faker-js/faker

# 测试
npm install -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event

# Lint
npm install -D eslint @typescript-eslint/parser @typescript-eslint/eslint-plugin
npm install -D eslint-plugin-react-hooks eslint-plugin-react-refresh prettier
```

### Stage F5-2: Agent 列表 + 创建/编辑（~60 分钟）

**目标**：可查看 Agent 列表（含状态脉冲）、创建新 Agent（含 L3 配置验证）

| 步骤 | 文件 | 说明 |
|------|------|------|
| 1. 定义 API 类型 | `api/types.ts` | Agent, ModelProfile, SSEEvent 等接口 |
| 2. Agent API 方法 | `api/agents.ts` | CRUD + 列表 + validate-config |
| 3. Agent Schema | `schemas/agent.ts` | Zod schema + 类型推导 |
| 4. Zustand Agent store | `stores/agentStore.ts` | 列表缓存 + 当前选中 |
| 5. React Query hook | `hooks/useAgents.ts` | useQuery/useMutation |
| 6. Agent 列表页 | `AgentListPage.tsx` + 子组件 | 搜索/筛选/表格/状态脉冲/统计条 |
| 7. Agent 创建/编辑页 | `AgentFormPage.tsx` + 子组件 | 3 步表单 + HermesConfigPanel |
| 8. Agent 状态组件 | `ai-native/AgentStatus.tsx` | 5 状态 + 脉冲动画 |

**`AgentTable.tsx` 列定义**：

```
勾选 | Agent 名称 | 模型 | 状态 (🔴脉冲圆点+文字) | 对话数 | 最后活跃 | 响应 (p50) | 操作 [⋯]
```

- 状态列使用 `AgentStatus` 组件（5 状态 + 脉冲动画）
- 响应列支持排序，延迟 > 5s 红色标记
- 操作列固定右侧

**`AgentFormPage.tsx` 三步骤**：

```
Step 1: Agent 名称 (必填) + 角色描述 (必填) + 系统提示词 (可选) + 标签
Step 2: 模型选择 (Select) + Temperature/Max Tokens/Top P (Slider)
         + [高级配置 ▾] max_iterations / tool_delay / context_engine / temperature 覆盖
         + 工具集绑定 (Checkbox.Group)
Step 3: 知识库绑定 (Select) + 已选知识库 (Tag closable) + 渠道绑定 (Checkbox)
         + [验证配置] 按钮 → POST /api/v1/agents/{id}/validate-config
```

### Stage F5-3: SSE 对话界面（~90 分钟）

**核心交互**：Agent 对话 → SSE 流式渲染 → AI-Native 体验（打字指示器/Thinking/置信度）

| 步骤 | 文件 | 说明 |
|------|------|------|
| 1. SSE 核心 hook | `hooks/useChatStream.ts` | **核心**：SSESessionParser + 节流 + AbortController + 重连 |
| 2. Chat store | `stores/chatStore.ts` | 消息 + 连接 + 置信度 + 会话列表 |
| 3. 对话 API | `api/chat.ts` | stream 方法含 last_event_id |
| 4. SSESessionParser | `sse/SSESessionParser.ts` | buffer/split/feed 跨 chunk 处理 |
| 5. 对话面板 | `ChatPanel.tsx` | 组合消息列表 + 输入框 |
| 6. 消息列表 | `MessageList.tsx` | 自动滚动 + 暂停逻辑 |
| 7. 消息气泡 | `MessageBubble.tsx` | 角色气泡 + 流式状态 |
| 8. AI-Native 组件 | `ai-native/` 全部 | TypingIndicator/StreamingText/ConfidenceBanner |
| 9. 输入框 | `ChatInput.tsx` | Enter 发送 + 提示词建议 + 连接状态 |
| 10. Agent 详情页 | `AgentDetailPage.tsx` | 信息面板 + 对话 + 历史会话侧栏 |

**`useChatStream.ts` 核心实现**：

```typescript
// hooks/useChatStream.ts — SSE 流式对话核心 hook
// 设计要点：
// 1. SSESessionParser 处理跨 chunk 截断
// 2. 200ms 节流 + 每 50 Token 强制渲染
// 3. AbortController 控制取消
// 4. last_event_id 支持断线重连（最多 3 次）
// 5. 7 种 SSE 事件处理（token/tool_start/tool_end/source_citation/confidence/done/error）

interface UseChatStreamOptions {
  agentId: string;
  conversationId?: string;
  lastEventId?: string;         // 断线重连
  onToken: (content: string) => void;
  onToolCall: (tool: string, args: any) => void;
  onToolResult: (tool: string, result: string) => void;
  onCitation: (citation: Citation) => void;
  onConfidence: (score: number, level: string) => void;
  onComplete: (usage: TokenUsage) => void;
  onError: (error: SSEError) => void;
}

// SSESessionParser 类
class SSESessionParser {
  private buffer: string = '';
  private onEvent: (eventType: string, data: any, eventId?: string) => void;
  private lastEventId: string | null = null;
  private abortController: AbortController;
  private retryCount = 0;
  private maxRetries = 3;

  constructor(onEvent, abortController) { /* ... */ }

  feed(chunk: string): void {
    this.buffer += chunk;
    const parts = this.buffer.split('\n\n');
    this.buffer = parts.pop() || '';  // 处理跨 chunk 截断
    for (const part of parts) {
      this._parseAndDispatch(part);
    }
  }

  cancel() { this.abortController.abort(); }
  getLastEventId() { return this.lastEventId; }
  canRetry() { return this.retryCount < this.maxRetries; }
}

// 节流渲染 — 200ms 或每 50 Token
let renderTimer: ReturnType<typeof setTimeout> | null = null;
const THROTTLE_MS = 200;
const TOKEN_BATCH_SIZE = 50;
let tokenCount = 0;

function throttledRender(forceRender: () => void) {
  tokenCount++;
  if (!renderTimer) {
    renderTimer = setTimeout(() => {
      forceRender();
      renderTimer = null;
    }, THROTTLE_MS);
  }
  if (tokenCount % TOKEN_BATCH_SIZE === 0) {
    clearTimeout(renderTimer!);
    renderTimer = null;
    forceRender();
  }
}
```

**SSE 事件前端处理矩阵（v2.0 协议）**：

| 事件类型 | 前端处理 | 渲染效果 | 设置状态 |
|---------|---------|---------|---------|
| `token` | `throttledRender()` 批量追加 | 流式文本 + 闪烁光标 | `isStreaming: true` |
| `tool_start` | 显示 "🔍 tool_name..." | 紫色通知条 | `currentTool: { name, status }` |
| `tool_end` | 显示 "✅ tool_name: result" | 工具完成通知 | `currentTool: null` |
| `source_citation` | 右上标 + Hover 卡片 | `[1]` 标记 + CitationPopover | `citations: [...]` |
| `confidence` | 更新底部置信度提示条 | 颜色 + 文字变化 | `confidence: score` |
| `done` | 停止光标，显示用量 | Token 数 + 延迟 + 成本 | `isStreaming: false` |
| `error` | 红色错误条 + 重试按钮 | 可恢复错误自动重连 | `error: message` |

**`MessageBubble.tsx` 状态矩阵**：

| 状态 | 气泡外观 | 附加元素 |
|------|---------|---------|
| 已发送（用户） | 右对齐，蓝色 `#2563EB` | 时间戳 |
| 流式输出中（AI） | 左对齐，灰底 `#F8FAFC` | 末尾闪烁光标 `┃` |
| Thinking 中（AI） | 左对齐，灰底 | 3-dot pulse "◆ ◆ ◆" + "⟳ Thinking..." |
| 已完成（AI） | 左对齐，灰底 | [👍][👎] 反馈按钮 |
| Tool Call | 左对齐，紫色背景 `#EEF2FF` | 工具名 + 状态 |
| 置信度提示 | 对话底部独立条 | 颜色 + 文字 + [转人工] |
| 错误消息 | 左对齐，红色背景 | 重试按钮 |

**`ChatPanel.tsx` 状态矩阵**：

| 状态 | UI 表现 | ChatInput 行为 |
|------|---------|---------------|
| 初始 | 空状态提示 + 建议问题 | 输入框可用 |
| 流式中 | 消息追加 + 打字指示器 | 禁用 + "停止生成" |
| 完成 | 消息完整 + 反馈按钮 | 输入框可用 |
| 连接错误 | 红色提示条 + 自动重试 | 可用 + "重新发送" |
| 置信度低 | 底部提示条 + 转人工 | 可用 |

### Stage F5-4: 知识库管理（~50 分钟）

**前置依赖**：后端 Phase 4 (Knowledge API)

| 步骤 | 文件 | 说明 |
|------|------|------|
| 1. 知识库 API | `api/knowledgeBases.ts` | CRUD + 文档上传/列表 |
| 2. KB Schema | `schemas/knowledgeBase.ts` | Zod schema |
| 3. KB Store | `stores/kbStore.ts` | 知识库/文档列表 |
| 4. 知识库列表页 | `KnowledgeBaseListPage.tsx` | 卡片网格 + 列表视图（Segmented） |
| 5. 知识库详情页 | `KnowledgeBaseDetailPage.tsx` | 文档树 + 文档列表 + 检索测试面板 |
| 6. 文档上传器 | `DocumentUploader.tsx` | Upload.Dragger + 进度 |
| 7. 检索测试面板 | `RetrievalTestPanel.tsx` | **新增**：Chroma + BM25 + RRF 检索测试 |

### Stage F5-5: 设置页 + 仪表盘 + 审计日志（~50 分钟）

| 步骤 | 文件 | 说明 |
|------|------|------|
| 1. ModelProfile API | `api/modelProfiles.ts` | CRUD + test-connection |
| 2. 设置页 | `SettingsPage.tsx` + 子组件 | 左侧导航 + 模型配置 + API 密钥 + 渠道 |
| 3. 仪表盘 | `DashboardPage.tsx` | KPI 卡片 + 图表趋势 + 最近对话 |
| 4. 审计日志页 | `AuditLogPage.tsx` | 日志表格 + 筛选 |

### Stage F5-6: Docker 构建 + Nginx 配置（~30 分钟）

| 步骤 | 文件 | 说明 |
|------|------|------|
| 1. Nginx 配置 | `nginx.conf` | SPA fallback + API 反代 + SSE 优化 |
| 2. Dockerfile | `Dockerfile` | 多阶段构建 |
| 3. 验证 | — | `npm run build` + `docker build` 成功 |

**`nginx.conf` SSE 关键配置**：

```nginx
location /api/ {
    proxy_pass http://backend:8000;
    proxy_http_version 1.1;
    proxy_set_header Connection '';

    # SSE: 必须关闭缓冲
    proxy_buffering off;
    proxy_cache off;
    chunked_transfer_encoding on;

    # SSE 长连接超时
    proxy_read_timeout 300s;
    proxy_send_timeout 300s;
}
```

---

## 5. 关键 API 类型定义

```typescript
// api/types.ts — v2.0 扩展类型

// === Agent (v2.0) ===
interface Agent {
  id: string;
  name: string;
  role_description: string;
  system_prompt?: string;
  status: 'online' | 'offline' | 'error' | 'paused' | 'thinking';
  model_profile_id?: string;
  knowledge_binding_id?: string;
  toolset_profile_id?: string;
  tags: string[];
  // v2.0 新字段
  avg_response_time_ms?: number;           // 最近 10 次 p50
  conversation_count: number;
  last_active_at?: string;
  hermes_status?: {
    pool_state: string;
    active_instances: number;
    max_conversations: number;
  };
  created_at: string;
  updated_at: string;
}

// === SSE Event (v2.0 扩展) ===
type SSEEvent =
  | { type: 'token'; content: string; id?: string }                    // 流式 Token
  | { type: 'tool_start'; tool_name: string; args?: any; id?: string } // 工具调用开始
  | { type: 'tool_end'; tool_name: string; result: string; id?: string } // 工具调用结束
  | { type: 'source_citation'; doc_name: string; paragraph: string; score?: number; id?: string }
  | { type: 'confidence'; score: number; level: 'high' | 'medium' | 'low'; id?: string }
  | { type: 'done'; token_usage: { input: number; output: number }; latency_ms?: number; id?: string }
  | { type: 'error'; content: string; code?: string; recoverable?: boolean; id?: string };

// === Citation ===
interface Citation {
  doc_name: string;
  paragraph: string;
  score?: number;
  page?: number;
}

// === Chat Message (v2.0 扩展) ===
interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  type: 'text' | 'markdown' | 'tool_call' | 'tool_result' | 'error';
  timestamp: string;
  citations?: Citation[];
  confidence?: number;
  confidence_level?: 'high' | 'medium' | 'low';
  metadata?: {
    model?: string;
    tokens_used?: number;
    latency_ms?: number;
    tool_calls?: ToolCall[];
  };
  feedback?: 'like' | 'dislike' | null;
}

// === Conversation (v2.0 新增) ===
interface Conversation {
  id: string;
  agent_id: string;
  title: string;
  message_count: number;
  created_at: string;
  updated_at: string;
  status: 'active' | 'archived';
}

// === Token Usage ===
interface TokenUsage {
  input: number;
  output: number;
}

// === Chat Request (v2.0 扩展) ===
interface ChatRequest {
  message: string;
  conversation_id?: string;
  last_event_id?: string;    // SSE v2: 断线重连
}
```

---

## 6. 状态管理设计

### 6.1 Zustand Store 定义

```typescript
// stores/chatStore.ts — v2.0 扩展：连接状态 + 置信度 + 会话管理
interface ChatState {
  // 当前会话
  messages: ChatMessage[];
  conversationId: string | null;
  lastEventId: string | null;    // SSE v2 重连支持
  isStreaming: boolean;
  error: string | null;
  confidence: { score: number; level: string } | null;
  currentTool: { name: string; status: 'running' | 'done'; result?: string } | null;
  connectionStatus: 'connected' | 'disconnected' | 'reconnecting' | 'offline';

  // 会话列表
  conversations: Conversation[];
  isLoadingHistory: boolean;

  // actions
  appendToken: (token: string) => void;
  addCitation: (citation: Citation) => void;
  setConfidence: (score: number, level: string) => void;
  setToolCall: (tool: string, status: string, result?: string) => void;
  setStreaming: (streaming: boolean) => void;
  setConnectionStatus: (status: string) => void;
  setLastEventId: (id: string) => void;
  finalize: (usage: TokenUsage) => void;
  setError: (error: string) => void;
  clearMessages: () => void;
  setFeedback: (messageId: string, feedback: 'like' | 'dislike') => void;
}

// stores/agentStore.ts
interface AgentState {
  agents: Agent[];
  currentAgentId: string | null;
  currentAgent: Agent | null;
  setCurrentAgent: (id: string | null) => void;
  setAgents: (agents: Agent[]) => void;
  addAgent: (agent: Agent) => void;
  updateAgent: (id: string, updates: Partial<Agent>) => void;
  removeAgent: (id: string) => void;
}
```

### 6.2 数据流

```
用户输入 → ChatInput.onSubmit()
  → useChatStream().sendMessage(message, conversationId)
    → ky.post(`/api/v1/agents/${agentId}/chat/stream`, { json: { message, conversation_id, last_event_id } })
      → response.body.getReader()
        → SSESessionParser.feed(chunk) — buffer + split('\n\n')
          → event 'token'  → throttledRender() → chatStore.appendToken(content)
          → event 'tool_start' → chatStore.setToolCall(name, 'running')
          → event 'tool_end'   → chatStore.setToolCall(name, 'done', result)
          → event 'source_citation' → chatStore.addCitation(citation)
          → event 'confidence' → chatStore.setConfidence(score, level)
          → event 'done' → chatStore.finalize(usage) → chatStore.setStreaming(false)
          → event 'error' → chatStore.setError(content)
            → recoverable=true → 自动重试 (最多 3 次, last_event_id)
            → recoverable=false → 显示重试按钮
```

---

## 7. 测试策略

| 测试类型 | 覆盖范围 | 工具 |
|---------|---------|------|
| 单元测试 | hooks (useChatStream), stores (chatStore/agentStore), SSESessionParser | Vitest |
| 组件测试 | MessageBubble, AgentStatus, ConfidenceBanner, TypingIndicator, AgentTable | Vitest + RTL |
| SSE 流式测试 | Mock ReadableStream + 跨 chunk 解析 + 节流渲染 + 重连逻辑 | Vitest + MSW |
| 交互测试 | Agent 创建流程、对话流程、知识库上传 | Vitest + RTL + MSW |

**关键测试用例**：

```typescript
// SSESessionParser.test.ts
it('should handle cross-chunk boundary split', async () => {
  const parser = new SSESessionParser(vi.fn(), new AbortController());
  parser.feed('data: {"type":"token","content":"Hel');  // 不完整 chunk
  parser.feed('lo"}\n\n');                                // 补全
  expect(onEvent).toHaveBeenCalledWith('token', { content: 'Hello' });
});

// useChatStream.test.ts — 节流渲染
it('should batch tokens and render every 50 tokens', async () => {
  // 模拟 100 个 token 事件
  // verify forceRender 被调用 2 次（50 Token + 50 Token）
});

// MessageBubble.test.tsx — AI-Native 置信度
it('should show purple thinking state when confidence is updating', () => {
  render(<MessageBubble message={msg} isStreaming={true} />);
  expect(screen.getByText('⟳')).toBeInTheDocument();
});

it('should show transfer button when confidence is low', () => {
  render(<ConfidenceBanner score={0.3} level="low" onTransfer={vi.fn()} />);
  expect(screen.getByText('转人工')).toBeInTheDocument();
});

// AgentStatus.test.tsx — 5 状态脉冲
it('should show pulsing green dot for online status', () => {
  render(<AgentStatus status="online" />);
  expect(screen.getByText('● 在线')).toBeInTheDocument();
});
```

---

## 8. 执行依赖图

```
Stage F5-1 (骨架 + 主题 + 布局 + SSESessionParser)
├── 后端 Phase 1 (API 基础路径可用)
│
├── Stage F5-2 (Agent 列表 + 表单 + AgentStatus 组件)
│   └── 后端 Phase 3 (Agent CRUD API + ModelProfile API + validate-config)
│
├── Stage F5-3 (SSE 对话 + AI-Native 组件集)
│   └── Stage F5-2 (Agent 就绪)
│   └── 后端 Phase 3 (SSE 对话 API v2: event_id + last_event_id)
│
├── Stage F5-4 (知识库管理 + 检索测试面板)
│   └── 后端 Phase 4 (Knowledge API + BM25 FTS5)
│
├── Stage F5-5 (设置页 + Dashboard + 审计日志)
│   └── 后端 Phase 3 (ModelProfile API)
│
└── Stage F5-6 (Docker 构建 + Nginx SSE 配置)
    └── Stage F5-1 ~ F5-5 (代码就绪)
```

**并行策略**：
- F5-1 与后端 Phase 1 并行（MSW mock 所有 API）
- F5-2/F5-3/F5-4 可并行开发（各自使用 MSW handler）
- F5-5/F5-6 可并行

---

## 9. 关键风险与应对

| 风险 | 可能性 | 影响 | 应对 |
|------|--------|------|------|
| SSE 在 Nginx 反代下被缓冲 | 中 | 高 — 首 Token 延迟增大 | `proxy_buffering off` 显式设置；开发环境直接访问后端 |
| react-markdown 每 Token 重解析 O(n²) | 高 | 高 — 长文本 UI 卡顿 | 200ms 节流 + 每 50 Token 强制渲染 |
| SSE chunk 边界截断 | 中 | 中 — JSON 解析失败 | SSESessionParser buffer + split('\n\n') 策略 |
| ReadableStream 浏览器兼容性 | 低 | 中 | 主流浏览器最新 2 版本均已支持 |
| AgentPool 并发状态不同步 | 低 | 中 — 实例数显示不准确 | 前端使用 React Query 轮询（30s interval） |
| 前端 XSS（AI 回复内容） | 低 | 高 | react-markdown 默认转义；Ant Design Typography.Text 安全 |
| SSE 连接数超过浏览器限制 | 中 | 低 | 同一时间最多 1 个 SSE 连接（当前 Agent 对话） |

---

## 10. AI-Native 组件规格速查

| 组件 | 路径 | Props | 核心动画 | 颜色 |
|------|------|-------|---------|------|
| AgentStatus | `ai-native/AgentStatus.tsx` | `status, size?` | pulse-online 2s / pulse-error 1.5s / pulse-thinking 1.5s | 见状态色板 |
| TypingIndicator | `ai-native/TypingIndicator.tsx` | `color?, dotCount?` | 3-dot pulse 1.4s (staggered 0.2s) | #6366F1 |
| StreamingText | `ai-native/StreamingText.tsx` | `content, speed?` | cursor blink 1s | — |
| ConfidenceBanner | `ai-native/ConfidenceBanner.tsx` | `score, level, onTransfer?` | fade-in 300ms | high=#10B981 / medium=#F59E0B / low=#DC2626 |
| CitationPopover | `ai-native/CitationPopover.tsx` | `citation` | — | — |
| FeedbackButtons | `ai-native/FeedbackButtons.tsx` | `messageId, initial?` | active scale 0.97 | like=#2563EB / dislike=#DC2626 |
| ConnectionStatus | `ai-native/ConnectionStatus.tsx` | `status` | — | connected=#10B981 / disconnected=#DC2626 |
| ToolCallNotification | `ai-native/ToolCallNotification.tsx` | `tool, status, result?` | fade-in 200ms | #EEF2FF bg + #6366F1 accent |

**AI-Native CSS 关键动画**：

```css
@keyframes pulse-online {
  0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
  50% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
}
@keyframes pulse-thinking {
  0%, 100% { box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.3); }
  50% { box-shadow: 0 0 0 8px rgba(99, 102, 241, 0.1); }
}
@keyframes typing-dot {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}
@keyframes stream-cursor {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}
```

---

## 附录：v1.0 → v2.0 变更摘要

| 变更项 | v1.0 | v2.0 |
|--------|------|------|
| 设计风格 | Ant Design 默认风格 | AI-Native UI (Primary) + Flat Design + Real-Time Monitoring |
| 色彩体系 | #2563EB + #F97316 | #2563EB + #6366F1 (AI 紫) + #F97316 |
| 字体 | Inter | Plus Jakarta Sans + JetBrains Mono |
| SSE 解析 | 内联 parseSSEEvents() | SSESessionParser 独立类 |
| SSE 渲染 | 每 Token 全量渲染 | 200ms 节流 + 每 50 Token 批量 |
| SSE 取消 | 无 | AbortController + useEffect cleanup |
| SSE 重连 | 无 | event_id + last_event_id + 3 次重试 |
| Agent 状态 | 3 状态 (online/offline/error) | 5 状态 (online/offline/error/paused/thinking) + 脉冲动画 |
| Agent 表格 | 基本列表 | 新增: 响应列 (p50) + 排序 + 批量操作栏 |
| Agent 表单 | 2 步 | 3 步 (新增: 渠道绑定 + 配置验证) |
| 对话气泡 | 基本消息 | AI-Native: 打字指示器 + Thinking + 流式光标 + 置信度 + 工具调用通知 |
| 知识库 | 基本 CRUD | 新增: BM25 索引状态 + 检索测试面板 |
| 文件结构 | 基本结构 | 新增: ai-native/ 组件库, sse/ 解析器, schemas/ Zod |
| Nginx | 基本配置 | SSE 专项优化 (proxy_buffering off, read_timeout 300s) |
