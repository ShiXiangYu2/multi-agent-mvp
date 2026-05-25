# 前端设计补充说明 — 6 项技术缺口 (v2.0)

> 补充对象：`frontend-implementation-plan.md` v2.0 + `ui-ux-design.md` v2.0
> 架构基线：架构设计 v2.0 (3-Phase Pipeline + SSE v2 + AgentPool 并发隔离 + 背压机制)
> 版本：v2.0 | 生成日期：2026-05-21

---

## 目录

1. [Error Handling 体系](#1-error-handling-体系)
2. [路由设计详化](#2-路由设计详化)
3. [Zod 校验 Schema](#3-zod-校验-schema)
4. [对话历史管理](#4-对话历史管理)
5. [Mock 数据层](#5-mock-数据层)
6. [构建配置](#6-构建配置)

---

## 1. Error Handling 体系

### 1.1 分层错误边界

```
<ErrorBoundary fallback={<GlobalErrorPage />}>           // L0: 全局兜底
  <RouterProvider>
    <ErrorBoundary fallback={<LayoutErrorFallback />}>   // L1: 布局级
      <AppLayout>
        <ErrorBoundary fallback={<PageErrorFallback />}> // L2: 页面级
          <PageContent />
        </ErrorBoundary>
        <ErrorBoundary fallback={null}>                  // L3: 模块级（仅日志，不阻断）
          <ChatPanel />
        </ErrorBoundary>
      </AppLayout>
    </ErrorBoundary>
  </RouterProvider>
</ErrorBoundary>
```

| 层级 | 范围 | 失败影响 | 用户可见反馈 |
|------|------|---------|-------------|
| L0 全局 | 整个 App | 严重 | 全屏错误页 + "返回首页"按钮 |
| L1 布局 | 侧边栏/顶栏 | 高 | 无法导航，显示简化布局 |
| L2 页面 | 当前页面内容 | 中 | 页面内嵌错误卡片 + "刷新"按钮 |
| L3 模块 | 单个组件（如 ChatPanel） | 低 | 模块级错误提示条 |

### 1.2 ErrorBoundary 组件实现

```typescript
// components/common/ErrorBoundary.tsx
interface ErrorBoundaryProps {
  children: React.ReactNode;
  fallback?: React.ReactNode | ((error: Error, reset: () => void) => React.ReactNode);
  onError?: (error: Error, errorInfo: React.ErrorInfo) => void;
  level?: 'global' | 'layout' | 'page' | 'module';
}
```

**行为规范：**

| level | 默认 fallback | 日志 | 恢复方式 |
|-------|--------------|------|---------|
| `global` | `GlobalErrorPage`（全屏） | `console.error` + 可选上报 API | 点击"返回首页" → 刷新页面 |
| `layout` | `LayoutErrorFallback`（保留侧边栏） | `console.error` | 自动重试一次 |
| `page` | `PageErrorFallback`（错误卡片） | `console.error` | 显示"重试"按钮 → `reset()` |
| `module` | `ErrorBanner`（黄色提示条） | `console.error` | 模块级别 `reset()` |

### 1.3 API 错误拦截器

```typescript
// api/client.ts — ky 实例配置
import ky from 'ky';
import { message } from 'antd';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export const apiClient = ky.create({
  prefixUrl: API_BASE,
  timeout: 30000,
  retry: {
    limit: 2,
    methods: ['get', 'put', 'delete'], // POST 不重试（避免重复提交）
    statusCodes: [408, 429, 500, 502, 503],
    delay: attempt => Math.min(1000 * 2 ** attempt, 10000),
  },
  hooks: {
    beforeRequest: [
      request => {
        const token = localStorage.getItem('auth_token');
        if (token) {
          request.headers.set('Authorization', `Bearer ${token}`);
        }
      },
    ],
    afterResponse: [
      async (_request, _options, response) => {
        if (!response.ok) {
          await handleApiError(response);
        }
        return response;
      },
    ],
  },
});

// 统一错误处理
async function handleApiError(response: Response): Promise<void> {
  const status = response.status;
  const body = await response.json().catch(() => ({}));
  const errorMsg = body.detail || body.message || `请求失败 (${status})`;

  switch (status) {
    case 401:
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
      break;
    case 403:
      message.warning('权限不足，请联系管理员');
      break;
    case 404:
      message.error('请求的资源不存在');
      break;
    case 422:
      throw { status, message: errorMsg, errors: body.errors };
    case 429:
      message.warning('请求过于频繁，请稍后重试');
      break;
    case 500:
    case 502:
    case 503:
      message.error('服务暂时不可用，请稍后重试');
      break;
    default:
      message.error(errorMsg);
  }

  throw { status, message: errorMsg };
}
```

### 1.4 网络状态检测

```typescript
// hooks/useNetworkStatus.ts
interface NetworkStatus {
  isOnline: boolean;
  wasOffline: boolean;    // 是否刚从离线恢复
  since: Date | null;     // 离线开始时间
}

// 实现：监听 window 'online' / 'offline' 事件
// 离线时：全站顶部显示黄色警告条 "网络已断开，正在自动重连..."
// 恢复时：自动重新请求失败的 API，3s 后关闭警告条
```

**UI 表现：**

```
┌─ 离线 Banner（全局顶部，固定）─────────────────────────────┐
│ ⚠️ 网络已断开，部分功能不可用     [知道了]                   │
└──────────────────────────────────────────────────────────┘

┌─ 断线重连 Banner ─────────────────────────────────────────┐
│ 🔄 网络已恢复，正在刷新数据...                               │
└──────────────────────────────────────────────────────────┘
```

### 1.5 错误展示组件

```typescript
// components/common/ErrorBanner.tsx
interface ErrorBannerProps {
  message: string;
  type: 'warning' | 'error';
  action?: { label: string; onClick: () => void };
  closable?: boolean;
}

// 页面级错误占位渲染：
// ┌──────────────────────────────────┐
// │  ❌                            │
// │  页面加载失败                    │
// │  请检查网络连接后重试            │
// │  [🔄 重试]   [返回首页]          │
// └──────────────────────────────────┘
```

### 1.6 SSE 连接断开恢复（v2.0 增强）

```typescript
// hooks/useChatStream.ts — 断线重连逻辑（v2.0 协议）
// 基于 SSE v2 的 event_id + last_event_id 机制：

// 1. 连接断开时 → 对话顶部显示紫色警告条 "连接已断开，正在重连..."
// 2. 自动重试 3 次（指数退避：1s, 2s, 4s）
// 3. 重试时发送 last_event_id → 后端恢复未消费的 token 流
// 4. 3 次均失败 → 显示手动重试按钮 + "重新发送"
// 5. 恢复后通过 last_event_id 延续未完成的流式输出

interface SSEErrorEvent {
  type: 'error';
  content: string;
  code?: string;
  recoverable: boolean;  // true → 自动重试；false → 用户手动
  id?: string;           // 重连用的 event_id
}

// SSE 超时控制
const SSE_TIMEOUT_MS = 30000;   // 30s 无数据视为断连
const MAX_RETRIES = 3;
const RETRY_DELAYS = [1000, 2000, 4000];
```

---

## 2. 路由设计详化

### 2.1 完整路由树

```typescript
// config/routes.ts
import { lazy } from 'react';

// 路由路径常量
export const ROUTES = {
  DASHBOARD: '/',
  AGENTS: '/agents',
  AGENT_CREATE: '/agents/new',
  AGENT_EDIT: '/agents/:id/edit',
  AGENT_DETAIL: '/agents/:id',
  AGENT_CHAT: '/agents/:id/chat',
  CONVERSATION: '/agents/:id/conversations/:conversationId',  // v2.0 新增
  KNOWLEDGE_BASES: '/knowledge',
  KNOWLEDGE_DETAIL: '/knowledge/:id',
  SETTINGS: '/settings',
  SETTINGS_MODELS: '/settings/models',
  SETTINGS_CHANNELS: '/settings/channels',
  SETTINGS_KEYS: '/settings/keys',
  AUDIT_LOG: '/audit',
  LOGIN: '/login',
  ONBOARDING: '/onboarding',
  NOT_FOUND: '/404',
  FORBIDDEN: '/403',
} as const;

// 路由配置
export interface RouteConfig {
  path: string;
  element: React.LazyExoticComponent<React.ComponentType>;
  guard?: 'auth' | 'onboarding' | 'none';
  layout?: 'app' | 'blank';
  title?: string;
}

// 懒加载所有页面
const routes: RouteConfig[] = [
  // 公开路由（无布局）
  { path: ROUTES.LOGIN,      element: lazy(() => import('../pages/LoginPage')),        guard: 'none',   layout: 'blank',  title: '登录' },
  { path: ROUTES.ONBOARDING, element: lazy(() => import('../pages/OnboardingPage')),    guard: 'none',   layout: 'blank',  title: '首次设置' },

  // 应用路由（AppLayout）
  { path: ROUTES.DASHBOARD,       element: lazy(() => import('../pages/DashboardPage')),             guard: 'auth', layout: 'app', title: '仪表盘' },
  { path: ROUTES.AGENTS,          element: lazy(() => import('../pages/AgentListPage')),              guard: 'auth', layout: 'app', title: 'Agent 管理' },
  { path: ROUTES.AGENT_CREATE,    element: lazy(() => import('../pages/AgentFormPage')),              guard: 'auth', layout: 'app', title: '创建 Agent' },
  { path: ROUTES.AGENT_EDIT,      element: lazy(() => import('../pages/AgentFormPage')),              guard: 'auth', layout: 'app', title: '编辑 Agent' },
  { path: ROUTES.AGENT_DETAIL,    element: lazy(() => import('../pages/AgentDetailPage')),            guard: 'auth', layout: 'app', title: 'Agent 详情' },
  { path: ROUTES.AGENT_CHAT,      element: lazy(() => import('../pages/AgentDetailPage')),            guard: 'auth', layout: 'app', title: 'Agent 对话' },
  { path: ROUTES.CONVERSATION,    element: lazy(() => import('../pages/AgentDetailPage')),            guard: 'auth', layout: 'app', title: '对话详情' },
  { path: ROUTES.KNOWLEDGE_BASES, element: lazy(() => import('../pages/KnowledgeBaseListPage')),      guard: 'auth', layout: 'app', title: '知识库' },
  { path: ROUTES.KNOWLEDGE_DETAIL,element: lazy(() => import('../pages/KnowledgeBaseDetailPage')),    guard: 'auth', layout: 'app', title: '知识库详情' },
  { path: ROUTES.SETTINGS,        element: lazy(() => import('../pages/SettingsPage')),               guard: 'auth', layout: 'app', title: '系统设置' },
  { path: ROUTES.AUDIT_LOG,       element: lazy(() => import('../pages/AuditLogPage')),               guard: 'auth', layout: 'app', title: '审计日志' },

  // 特殊状态页
  { path: ROUTES.NOT_FOUND, element: lazy(() => import('../pages/NotFoundPage')), guard: 'none', layout: 'blank', title: '404' },
  { path: ROUTES.FORBIDDEN, element: lazy(() => import('../pages/ForbiddenPage')), guard: 'none', layout: 'blank', title: '403' },
];

export const CATCH_ALL_ROUTE = { path: '*', element: lazy(() => import('../pages/NotFoundPage')), guard: 'none', layout: 'blank' };
```

### 2.2 AuthGuard 守卫

```typescript
// components/auth/AuthGuard.tsx
interface AuthGuardProps {
  children: React.ReactNode;
}

// 逻辑：
// 1. 检查 localStorage 是否有 auth_token
// 2. 有 token → 正常渲染 children
// 3. 无 token → 检查是否首次使用（onboarding 状态）
//    a. 首次使用 → 重定向到 /onboarding
//    b. 非首次 → 重定向到 /login
// 4. 登录页 /onboarding 页不经过此守卫

// 首次使用检测：
const IS_ONBOARDED_KEY = 'platform_onboarded';
const isOnboarded = localStorage.getItem(IS_ONBOARDED_KEY) === 'true';
```

### 2.3 404 / 403 页面

```typescript
// pages/NotFoundPage.tsx
// 布局：空白布局（无侧边栏）
// 内容：大号 404 文字 + 插画 + "页面不存在" + [返回首页] 按钮
```

```
┌──────────────────────────────────────────┐
│                                          │
│              404                         │
│         页面不存在                        │
│    您访问的页面可能已被删除或移动          │
│        [🏠 返回首页]                      │
│                                          │
└──────────────────────────────────────────┘
```

### 2.4 路由加载过渡

```typescript
<Suspense fallback={<PageLoading />}>
  <Outlet />
</Suspense>

// components/common/PageLoading.tsx
// 使用 Ant Design Skeleton 模拟页面骨架
// Dashboard: 4 个统计卡片骨架 + 图表骨架
// 列表页: 表格骨架（5 行）
// 表单页: 表单骨架（4 个字段）
```

### 2.5 面包屑集成

```typescript
// 自动从路由配置生成面包屑
const breadcrumbMap: Record<string, string> = {
  [ROUTES.DASHBOARD]: '仪表盘',
  [ROUTES.AGENTS]: 'Agent 管理',
  [ROUTES.AGENT_CREATE]: '创建 Agent',
  [ROUTES.KNOWLEDGE_BASES]: '知识库',
  [ROUTES.SETTINGS]: '系统设置',
  [ROUTES.AUDIT_LOG]: '审计日志',
};

// 实现：useLocation → 解析 pathname → 逐段匹配 breadcrumbMap
// 渲染：Ant Design Breadcrumb 组件
// 样式：位置在 PageHeader 中，标题上方
```

---

## 3. Zod 校验 Schema

### 3.1 Agent 表单 Schema

```typescript
// schemas/agent.ts
import { z } from 'zod';

export const agentCreateSchema = z.object({
  name: z
    .string()
    .min(1, '请输入 Agent 名称')
    .max(50, '名称最长 50 个字符')
    .regex(/^[a-zA-Z0-9\u4e00-\u9fa5\s\-_]+$/, '名称只能包含中文、字母、数字、空格、- 和 _'),
  role_description: z
    .string()
    .min(10, '角色描述至少 10 个字')
    .max(2000, '角色描述最长 2000 字'),
  system_prompt: z
    .string()
    .max(4000, '系统提示词最长 4000 字')
    .optional()
    .or(z.literal('')),
  model_profile_id: z
    .string()
    .uuid('请选择有效的模型配置')
    .optional()
    .or(z.literal('')),
  knowledge_binding_id: z
    .string()
    .uuid()
    .optional()
    .or(z.literal('')),
  toolset_profile_id: z
    .string()
    .uuid()
    .optional()
    .or(z.literal('')),
  tags: z
    .array(z.string().max(20))
    .max(10, '最多 10 个标签')
    .optional()
    .default([]),
  // v2.0 新增渠道绑定
  channels: z
    .array(z.enum(['web', 'lark', 'dingtalk', 'wecom', 'slack', 'telegram']))
    .optional()
    .default(['web']),
});

export const agentUpdateSchema = agentCreateSchema.partial();

export const agentFilterSchema = z.object({
  search: z.string().max(100).optional(),
  status: z.enum(['online', 'offline', 'error', 'paused', 'thinking']).optional(),  // v2.0: 5 状态
  model_id: z.string().uuid().optional(),
  page: z.coerce.number().int().min(1).default(1),
  page_size: z.coerce.number().int().min(1).max(100).default(20),
});

export type AgentCreateInput = z.infer<typeof agentCreateSchema>;
export type AgentUpdateInput = z.infer<typeof agentUpdateSchema>;
export type AgentFilter = z.infer<typeof agentFilterSchema>;
```

### 3.2 ModelProfile Schema

```typescript
// schemas/modelProfile.ts
export const modelProfileSchema = z.object({
  name: z.string().min(1, '请输入配置名称').max(50),
  provider: z.enum(['ollama', 'openai', 'anthropic', 'openai_compatible'], {
    errorMap: () => ({ message: '请选择模型提供者' }),
  }),
  model: z.string().min(1, '请输入模型名称').max(100),
  base_url: z.string().url('请输入有效的 URL').or(z.literal('')),
  api_key: z.string().min(1, '请输入 API Key').max(500),
  max_tokens: z.coerce.number().int().min(1).max(131072).default(4096),
  is_default: z.boolean().default(false),
});

export type ModelProfileInput = z.infer<typeof modelProfileSchema>;
```

### 3.3 Hermes L3 Config Schema（v2.0 新增）

```typescript
// schemas/hermesConfig.ts
// 与后端 HermesConfig Pydantic 模型 (extra="forbid") 对照
export const hermesConfigSchema = z.object({
  max_iterations: z.coerce.number().int().min(1).max(100).default(25),
  tool_delay: z.coerce.number().min(0.0).max(10.0).default(0.5),
  context_engine: z.string().optional(),
  max_tokens: z.coerce.number().int().min(1).max(128000).optional(),
  temperature: z.coerce.number().min(0.0).max(2.0).optional(),
  top_p: z.coerce.number().min(0.0).max(1.0).optional(),
});

// 配置验证结果类型
export interface ConfigValidationResult {
  valid: boolean;
  errors?: Array<{ field: string; message: string }>;
}
```

### 3.4 Pydantic ↔ Zod 对照表

| 字段 | Pydantic (Python) | Zod (TypeScript) | 差异处理 |
|------|------------------|-----------------|---------|
| `name` | `str, Field(max_length=50)` | `z.string().max(50)` | 一致 |
| `role_description` | `str, Field(min_length=10, max_length=2000)` | `z.string().min(10).max(2000)` | 一致 |
| `model_profile_id` | `UUID, optional` | `z.string().uuid().optional()` | Zod 加 `.uuid()` 校验 |
| `status` | `Enum('online','offline','error','paused','thinking')` | `z.enum([...])` | 一致（5 状态） |
| `max_tokens` | `int, Field(ge=1, le=131072)` | `z.coerce.number().int().min(1).max(131072)` | Zod 加 `coerce` |
| `max_iterations` | `int, Field(ge=1, le=100)` | `z.coerce.number().int().min(1).max(100)` | Hermes L3 配置 |
| `tool_delay` | `float, Field(ge=0.0, le=10.0)` | `z.coerce.number().min(0).max(10)` | Hermes L3 配置 |
| `created_at` | `datetime (UTC ISO 8601)` | `z.string().datetime()` | 前端不做 datetime 校验 |

### 3.5 Form 集成策略

Sprint 1 策略：表单使用 Ant Design Form `rules` 做即时校验，提交前跑一次 Zod schema 做兜底校验。

```typescript
function handleSubmit(values: AgentCreateInput) {
  const result = agentCreateSchema.safeParse(values);
  if (!result.success) {
    const fieldErrors = result.error.errors.map(e => ({
      name: e.path.join('.'),
      errors: [e.message],
    }));
    form.setFields(fieldErrors);
    return;
  }
  apiClient.post('agents', { json: result.data });
}
```

---

## 4. 对话历史管理

### 4.1 数据结构

```typescript
// types/conversation.ts — v2.0 扩展
interface Conversation {
  id: string;
  agent_id: string;
  title: string;
  message_count: number;
  created_at: string;               // ISO 8601 UTC
  updated_at: string;               // 最后消息时间
  status: 'active' | 'archived';
  last_event_id?: string;           // SSE v2: 最后事件 ID，用于断线重连
}

// 扩展 chatStore 以支持多会话 + SSE v2
interface ChatState {
  // 会话列表
  conversations: Conversation[];
  currentConversationId: string | null;
  isLoadingHistory: boolean;
  lastEventId: string | null;       // SSE v2 重连点

  // 当前会话消息
  messages: ChatMessage[];
  isStreaming: boolean;
  connectionStatus: 'connected' | 'disconnected' | 'reconnecting' | 'offline';
  error: string | null;
  confidence: { score: number; level: string } | null;
  currentTool: { name: string; status: string; result?: string } | null;

  // 会话管理操作
  loadConversations: (agentId: string) => Promise<void>;
  switchConversation: (conversationId: string) => Promise<void>;
  createConversation: (agentId: string) => Promise<string>;
  deleteConversation: (conversationId: string) => Promise<void>;
  renameConversation: (conversationId: string, title: string) => Promise<void>;

  // 消息操作
  appendToken: (token: string) => void;
  addCitation: (citation: Citation) => void;
  setConfidence: (score: number, level: string) => void;
  setToolCall: (tool: string, status: string, result?: string) => void;
  setLastEventId: (id: string) => void;
  setConnectionStatus: (status: string) => void;
  finalize: (usage: TokenUsage) => void;
  setError: (error: string) => void;
  clearMessages: () => void;
  setFeedback: (messageId: string, feedback: 'like' | 'dislike') => void;
}
```

### 4.2 会话侧栏组件

```
┌─ AgentDetailPage ──────────────────────────────────────┐
│ ← Agent 列表    客服助手        [⚙ 配置]               │
│                                                         │
│ ┌─ ConversationHistory (260px) ─┬─ ChatPanel ──────────┐│
│ │ 对话历史                      │                      ││
│ │                               │  [主对话区域...]     ││
│ │ 🔍 搜索对话                   │                      ││
│ │                               │                      ││
│ │ 今天                          │                      ││
│ │ ├─ 📝 帮我查一下昨天的销售数据  │                      ││
│ │ ├─ 💬 展示数据趋势图          │                      ││
│ │ └─ 📝 创建工单                │                      ││
│ │                               │                      ││
│ │ 昨天                          │                      ││
│ │ ├─ 📝 查询客户信息            │                      ││
│ │ └─ 📝 生成周报                │                      ││
│ │                               │                      ││
│ │ [+ 新建对话]                  │                      ││
│ └───────────────────────────────┴──────────────────────┘│
└─────────────────────────────────────────────────────────┘
```

| 组件 | 功能 |
|------|------|
| 搜索框 | 按会话标题搜索，300ms debounce |
| 日期分组 | 今天/昨天/更早三级折叠组 |
| 会话项 | 图标 + 标题 + 右击菜单 + last_event_id 标签 |
| 右键菜单 | 重命名 / 删除 / 复制 ID |
| 新建对话 | 创建新会话，自动切换，清空消息区 |
| 断连恢复 | 显示 last_event_id，支持重连至断点 |

### 4.3 会话持久化策略

```
首次对话 → POST /api/v1/agents/{id}/conversations → 后端创建 → 返回 conversation_id
消息发送 → POST /api/v1/agents/{id}/chat/stream
           body: { message, conversation_id, last_event_id }
页面刷新 → GET /api/v1/agents/{id}/conversations → 加载会话列表
切换会话 → GET /api/v1/conversations/{id}/messages?last_event_id={id} → 历史消息
断线重连 → POST 同上，带 last_event_id → 后端从断点恢复
```

**本地缓存策略（离线时备用）：**

```typescript
const CONVERSATION_CACHE_KEY = 'chat_conversation_cache';
const MESSAGE_CACHE_PREFIX = 'chat_messages_';

interface ConversationCache {
  [agentId: string]: {
    conversations: Conversation[];
    cachedAt: string;
  };
}
```

**消息加载策略：**

```
进入 Agent 详情页
  ├── 有 conversation_id in URL → 加载该会话消息 + last_event_id
  ├── 无 conversation_id → 加载最近活跃会话
  └── 无任何会话 → 显示空状态
```

### 4.4 标题自动生成

```typescript
// 新会话的第一条消息发送后，后端自动生成标题：
// - 取用户消息的前 20 个字作为标题
// - 支持用户手动修改
export function generateTitle(message: string): string {
  const cleaned = message.replace(/[\n\r]+/g, ' ').trim();
  return cleaned.length > 20 ? cleaned.slice(0, 20) + '...' : cleaned;
}
```

---

## 5. Mock 数据层

### 5.1 MSW 设置

```bash
npm install -D msw@latest
npx msw init public/ --save   # 生成 Service Worker
```

### 5.2 Handlers 定义

```typescript
// mocks/handlers/agents.ts — v2.0: 5 状态 + 响应时间 + 脉冲状态
const mockAgents = [
  {
    id: 'a1b2c3d4-e5f6-7890-abcd-ef1234567890',
    name: '客服助手',
    role_description: '你是一个专业的客服助手...',
    status: 'online' as const,
    model_profile_id: 'm1',
    tags: ['客服', '售前'],
    avg_response_time_ms: 1200,
    conversation_count: 1284,
    last_active_at: '2026-05-21T10:30:00Z',
    hermes_status: { pool_state: 'active', active_instances: 3, max_conversations: 5 },
    created_at: '2026-05-20T08:00:00Z',
    updated_at: '2026-05-21T10:30:00Z',
  },
  {
    id: 'b2c3d4e5-f6a7-8901-bcde-f12345678901',
    name: '数据提取专员',
    role_description: '你负责从非结构化文本中提取结构化数据...',
    status: 'error' as const,
    model_profile_id: 'm2',
    tags: ['数据', '自动化'],
    avg_response_time_ms: null,
    conversation_count: 523,
    last_active_at: '2026-05-21T09:15:00Z',
    hermes_status: { pool_state: 'error', active_instances: 0, max_conversations: 5 },
    created_at: '2026-05-19T14:00:00Z',
    updated_at: '2026-05-21T09:15:00Z',
  },
  {
    id: 'c3d4e5f6-a7b8-9012-cdef-123456789012',
    name: '代码审查 Agent',
    role_description: '你负责审查代码质量...',
    status: 'offline' as const,
    model_profile_id: 'm3',
    tags: ['开发', '代码'],
    avg_response_time_ms: null,
    conversation_count: 89,
    last_active_at: '2026-05-20T16:00:00Z',
    hermes_status: { pool_state: 'inactive', active_instances: 0, max_conversations: 5 },
    created_at: '2026-05-18T10:00:00Z',
    updated_at: '2026-05-20T16:00:00Z',
  },
];

// 完整 handler 列表
export const agentHandlers = [
  http.get('/api/v1/agents', async ({ request }) => {
    await delay(300);
    const url = new URL(request.url);
    const status = url.searchParams.get('status');
    const search = url.searchParams.get('search');

    let filtered = [...mockAgents];
    if (status) filtered = filtered.filter(a => a.status === status);
    if (search) filtered = filtered.filter(a => a.name.includes(search));

    return HttpResponse.json({
      items: filtered,
      total: filtered.length,
      page: 1,
      page_size: 20,
    });
  }),

  // ... CRUD handlers
];
```

### 5.3 SSE 流式 Mock（v2.0 新增：含所有事件类型 + event_id）

```typescript
// mocks/handlers/chat.ts — SSE 流式对话 mock
// 模拟 7 种事件类型 + event_id 支持

http.post('/api/v1/agents/:id/chat/stream', async ({ request }) => {
  await delay(500);
  const body = await request.json() as any;
  const { message, conversation_id, last_event_id } = body;

  // 构造 SSE 响应流
  const encoder = new TextEncoder();
  const stream = new ReadableStream({
    async start(controller) {
      let eventId = 0;

      // 检查 last_event_id → 从断点恢复
      if (last_event_id) {
        // 模拟从断点恢复：跳过已消费的事件
        eventId = parseInt(last_event_id) + 1;
      }

      // 1. tool_start: 模拟 Agent 调用工具
      await delay(800);
      controller.enqueue(encoder.encode(
        `id: ${eventId++}\nevent: tool_start\ndata: ${JSON.stringify({ tool_name: 'web_search', args: { query: message } })}\n\n`
      ));

      // 2. Thinking 状态
      await delay(1200);

      // 3. 流式 Token
      const response = `好的，我来回答这个问题。\n\n以下是详细分析...`;
      for (const char of response) {
        controller.enqueue(encoder.encode(
          `id: ${eventId++}\nevent: token\ndata: ${JSON.stringify({ content: char })}\n\n`
        ));
        await delay(30);  // 30ms/token
      }

      // 4. tool_end
      controller.enqueue(encoder.encode(
        `id: ${eventId++}\nevent: tool_end\ndata: ${JSON.stringify({ tool_name: 'web_search', result: '找到 3 条结果' })}\n\n`
      ));

      // 5. source_citation
      controller.enqueue(encoder.encode(
        `id: ${eventId++}\nevent: source_citation\ndata: ${JSON.stringify({ doc_name: '产品手册.pdf', paragraph: 'A 产品最大负载 1000kg...', score: 0.92 })}\n\n`
      ));

      // 6. confidence
      controller.enqueue(encoder.encode(
        `id: ${eventId++}\nevent: confidence\ndata: ${JSON.stringify({ score: 0.85, level: 'high' })}\n\n`
      ));

      // 7. done
      await delay(300);
      controller.enqueue(encoder.encode(
        `id: ${eventId++}\nevent: done\ndata: ${JSON.stringify({ token_usage: { input: 150, output: 200 }, latency_ms: 3500 })}\n\n`
      ));

      controller.close();
    },
  });

  return new HttpResponse(stream, {
    headers: {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive',
    },
  });
});
```

### 5.4 Mock 数据工厂

```typescript
// mocks/factories.ts — 使用 faker 生成随机测试数据
// 依赖：npm install -D @faker-js/faker

import { faker } from '@faker-js/faker';

export function createMockAgent(overrides?: Partial<Agent>): Agent {
  return {
    id: faker.string.uuid(),
    name: faker.person.jobTitle(),
    role_description: faker.lorem.paragraph(),
    system_prompt: faker.lorem.sentences(3),
    status: faker.helpers.arrayElement(['online', 'offline', 'error', 'paused', 'thinking']),
    model_profile_id: faker.string.uuid(),
    knowledge_binding_id: faker.string.uuid(),
    tags: faker.helpers.multiple(() => faker.lorem.word(), { count: { min: 0, max: 4 } }),
    avg_response_time_ms: faker.number.int({ min: 500, max: 5000 }),
    conversation_count: faker.number.int({ min: 0, max: 5000 }),
    last_active_at: faker.date.recent().toISOString(),
    hermes_status: {
      pool_state: faker.helpers.arrayElement(['active', 'inactive', 'error']),
      active_instances: faker.number.int({ min: 0, max: 5 }),
      max_conversations: 5,
    },
    created_at: faker.date.recent().toISOString(),
    updated_at: faker.date.recent().toISOString(),
    ...overrides,
  };
}

export function createMockAgents(count = 10): Agent[] {
  return Array.from({ length: count }, () => createMockAgent());
}
```

### 5.5 开发环境切换

```typescript
// mocks/browser.ts
import { setupWorker } from 'msw/browser';
import { agentHandlers } from './handlers/agents';
import { knowledgeHandlers } from './handlers/knowledge';
import { chatHandlers } from './handlers/chat';
import { settingsHandlers } from './handlers/settings';

export const worker = setupWorker(
  ...agentHandlers,
  ...knowledgeHandlers,
  ...chatHandlers,
  ...settingsHandlers,
);

// main.tsx — 条件启用
async function bootstrap() {
  if (import.meta.env.DEV && import.meta.env.VITE_ENABLE_MOCKS === 'true') {
    const { worker } = await import('../mocks/browser');
    await worker.start({
      onUnhandledRequest: 'bypass',
    });
  }

  const root = document.getElementById('root')!;
  createRoot(root).render(<App />);
}

bootstrap();
```

```bash
# .env.development
VITE_API_BASE_URL=/api/v1
VITE_ENABLE_MOCKS=true

# .env.production
VITE_API_BASE_URL=/api/v1
VITE_ENABLE_MOCKS=false
```

---

## 6. 构建配置

### 6.1 完整 Vite 配置

```typescript
// vite.config.ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],

  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      '@api': path.resolve(__dirname, './src/api'),
      '@components': path.resolve(__dirname, './src/components'),
      '@ai-native': path.resolve(__dirname, './src/components/ai-native'),
      '@pages': path.resolve(__dirname, './src/pages'),
      '@hooks': path.resolve(__dirname, './src/hooks'),
      '@stores': path.resolve(__dirname, './src/stores'),
      '@config': path.resolve(__dirname, './src/config'),
      '@theme': path.resolve(__dirname, './src/theme'),
      '@schemas': path.resolve(__dirname, './src/schemas'),
      '@types': path.resolve(__dirname, './src/types'),
      '@sse': path.resolve(__dirname, './src/sse'),
      '@mocks': path.resolve(__dirname, './src/mocks'),
    },
  },

  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',   // FastAPI 后端地址
        changeOrigin: true,
        configure: (proxy) => {
          proxy.on('proxyReq', (proxyReq) => {
            proxyReq.setHeader('Connection', 'keep-alive');
          });
        },
      },
    },
  },

  build: {
    outDir: 'dist',
    sourcemap: false,
    chunkSizeWarningLimit: 500,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom', 'react-router-dom'],
          antd: ['antd', '@ant-design/icons'],
          chart: ['chart.js', 'react-chartjs-2'],
          markdown: ['react-markdown', 'remark-gfm'],
        },
      },
    },
  },

  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test/setup.ts',
    css: true,
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      include: ['src/**/*.{ts,tsx}'],
      exclude: [
        'src/**/*.d.ts',
        'src/**/*.test.{ts,tsx}',
        'src/vite-env.d.ts',
        'src/mocks/**',
      ],
    },
  },
});
```

### 6.2 TypeScript 配置

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "resolveJsonModule": true,
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "noEmit": true,

    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"],
      "@api/*": ["src/api/*"],
      "@components/*": ["src/components/*"],
      "@ai-native/*": ["src/components/ai-native/*"],
      "@pages/*": ["src/pages/*"],
      "@hooks/*": ["src/hooks/*"],
      "@stores/*": ["src/stores/*"],
      "@config/*": ["src/config/*"],
      "@theme/*": ["src/theme/*"],
      "@schemas/*": ["src/schemas/*"],
      "@types/*": ["src/types/*"],
      "@sse/*": ["src/sse/*"],
      "@mocks/*": ["src/mocks/*"]
    }
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

### 6.3 环境变量文件

```bash
# .env.development
VITE_API_BASE_URL=/api/v1
VITE_ENABLE_MOCKS=true
VITE_APP_TITLE=Multi-Agent Platform (Dev)

# .env.production
VITE_API_BASE_URL=/api/v1
VITE_ENABLE_MOCKS=false
VITE_APP_TITLE=多 Agent 数字专员协作平台
```

```typescript
// src/env.d.ts
/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
  readonly VITE_ENABLE_MOCKS: string;
  readonly VITE_APP_TITLE: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
```

### 6.4 ESLint + Prettier 配置

```json
// .eslintrc.cjs
module.exports = {
  root: true,
  env: { browser: true, es2022: true },
  extends: [
    'eslint:recommended',
    'plugin:@typescript-eslint/recommended',
    'plugin:react-hooks/recommended',
    'prettier',
  ],
  ignorePatterns: ['dist', '.eslintrc.cjs', 'public/mockServiceWorker.js'],
  parser: '@typescript-eslint/parser',
  plugins: ['react-refresh'],
  rules: {
    'react-refresh/only-export-components': ['warn', { allowConstantExport: true }],
    '@typescript-eslint/no-unused-vars': ['warn', { argsIgnorePattern: '^_' }],
    '@typescript-eslint/no-explicit-any': 'warn',
  },
};

// .prettierrc
{
  "semi": true,
  "singleQuote": true,
  "tabWidth": 2,
  "trailingComma": "all",
  "printWidth": 100,
  "arrowParens": "always"
}
```

### 6.5 NPM Scripts

```json
{
  "scripts": {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "preview": "vite preview",
    "test": "vitest run",
    "test:watch": "vitest",
    "test:coverage": "vitest run --coverage",
    "lint": "eslint . --ext ts,tsx --report-unused-disable-directives --max-warnings 0",
    "format": "prettier --write 'src/**/*.{ts,tsx,css,json}'",
    "type-check": "tsc --noEmit"
  }
}
```

---

## 附录：与现有文档的映射关系

| 本补充章节 | 对应原始文档 | 补充了什么 |
|-----------|-------------|-----------|
| §1 Error Handling | `frontend-implementation-plan.md` §3 | 分层策略、API 拦截器、网络检测、SSE 重连 (event_id) |
| §2 路由设计 | `frontend-implementation-plan.md` §4 Stage F5-1 | 完整路由树 + conversation 路由 + AuthGuard + breadcrumb |
| §3 Zod Schema | `frontend-implementation-plan.md` §5 | Agent 5 状态、Hermes L3 Config、channels、validate-config |
| §4 对话历史 | `frontend-implementation-plan.md` §4 Stage F5-3 | 数据结构 (last_event_id)、SSE v2 重连、连接状态跟踪 |
| §5 Mock 数据 | `frontend-implementation-plan.md` §10 | 5 状态 mock、SSE 完整事件流 mock (含 event_id)、Faker 工厂 |
| §6 构建配置 | `frontend-implementation-plan.md` §4 Stage F5-1 + F5-6 | Vite alias (ai-native/sse)、SSE 代理优化、TS paths |
