# 多 Agent 数字专员协作平台 — 架构设计文档 v2.0

> **文档状态**：已定稿 | **版本**：v2.0 | **架构基线**：PRD v2.1 + CONSTITUTION v2.3
> **生成日期**：2026-05-21 | **作者**：Software Architect
> **核心变更**：Hermes Agent v0.14 深度集成、AstrBot 风格 Pipeline + EventBus、Chroma + BM25 + RRF 混合检索、C4 模型全视图。当前对外产品方向已收敛为中小微企业服务协同 AI SaaS，Agent 作为内部执行引擎。

---

## 目录

1. [架构概览](#1-架构概览)
2. [C4 模型视图](#2-c4-模型视图)
3. [分层架构详解](#3-分层架构详解)
4. [核心组件设计](#4-核心组件设计)
5. [数据架构](#5-数据架构)
6. [API 设计规范](#6-api-设计规范)
7. [安全架构](#7-安全架构)
8. [部署架构](#8-部署架构)
9. [可观测性与 AI 评估](#9-可观测性与-ai-评估)
10. [架构决策记录 (ADR)](#10-架构决策记录-adr)
11. [质量属性权衡](#11-质量属性权衡)
12. [风险与缓解](#12-风险与缓解)

---

## 1. 架构概览

### 1.1 架构风格

| 维度 | 选择 | 说明 |
|------|------|------|
| **通信范式** | Event-Driven + Layered Hybrid | Pipeline + EventBus (asyncio.Queue) 作为消息唯一入口，组织按 4 层分层 |
| **组织分层** | 4-Tier Layered | Frontend (React) → Management API (FastAPI) → Runtime Orchestration (Hermes) → Storage (SQLite + Chroma) |
| **Agent 集成** | Embedded Library | Hermes AIAgent 作为 Python 库内嵌，非独立进程，通过 Agent 池管理 |
| **多通道** | Adapter Pattern | Hermes Gateway 统一适配 15+ IM 平台，消息统一进入 EventBus |
| **工作流编排** | ACP Protocol | 基于 Hermes ACP 协议的 Agent 间通信，支持串行/并行/条件/审批节点 |
| **部署模型** | Single-Node Monolithic | Docker Compose 单机部署，v1.1+ 支持水平扩展 |

> **产品落点补充**：该架构首先用于企服服务协同 AI SaaS。对外对象是客户企业、服务目录、服务工单、材料清单、材料预审、进度门户和交付报告；对内才是 Agent、Pipeline 和 RAG。

### 1.2 架构原则

| # | 原则 | 说明 |
|---|------|------|
| 1 | **单一消息入口** | 所有消息（Web UI / IM 平台）统一通过 EventBus 进入 Pipeline，确保可追溯 |
| 2 | **Pipeline 化处理** | 消息处理必须经过 9 阶段 Pipeline，安全过滤和审计不遗漏 |
| 3 | **Agent 运行时抽象** | 通过 `AgentRunner` 策略模式抽象 Agent 执行，支持 Hermes/Dify/Coze 多后端切换 |
| 4 | **配置与运行时分离** | Agent 配置持久化在 SQLite，运行时实例由 Agent 池按需创建/回收 |
| 5 | **三库分离** | SQLite（业务数据）+ Chroma（向量检索）+ Hermes State DB（会话/记忆）各司其职 |
| 6 | **安全纵深防御** | 入站（CORS→Auth→RateLimit）→ 运行时（API Key 加密）→ 出站（OutputFilter→AuditLog）三层防护 |
| 7 | **可插拔 Stage** | Pipeline Stage 通过 `@register_stage` 装饰器注册，支持运行时动态增删和熔断 |
| 8 | **可观测性优先** | 所有 AI 调用记录审计日志，Pipeline 各 Stage 埋点 Prometheus 指标 |

### 1.3 关键指标基线

| 指标 | 目标值 | 测量方式 |
|------|--------|----------|
| API 端到端延迟 (p95) | < 2s | Prometheus Histogram |
| SSE 首 Token 延迟 | < 500ms | Prometheus Histogram |
| RAG 检索延迟 (p95) | < 2s | Pipeline Stage 埋点 |
| Agent 池实例上限 | 128 | Gauge 指标 |
| 单机并发用户数 | 5-10 | 负载测试 |
| 数据保留—对话历史 | 90 天 | 定时清理任务 |
| 数据保留—审计日志 | 365 天 | 定时归档任务 |

---

## 2. C4 模型视图

### 2.1 系统上下文 (C1)

```mermaid
C4Context
  title System Context — 多 Agent 数字专员协作平台

  Person(business_user, "业务人员", "销售主管、运营经理等零代码用户，通过 Web UI 配置 Agent 和编排工作流")
  Person(it_admin, "IT 管理员", "负责部署和维护平台，管理 LLM 连接和系统配置")
  Person(end_user, "终端用户", "通过飞书/钉钉/企微等 IM 平台与 AI 专员交互的客户")

  System(system, "多 Agent 数字专员协作平台", "零代码 Agent 创建、DAG 编排、多通道接入、RAG 知识库")

  System_Ext(im_feishu, "飞书")
  System_Ext(im_dingtalk, "钉钉")
  System_Ext(im_wecom, "企业微信")
  System_Ext(im_slack, "Slack")
  System_Ext(im_telegram, "Telegram")
  System_Ext(llm_ollama, "Ollama (私有 LLM)")
  System_Ext(llm_openai, "OpenAI 兼容 API")
  System_Ext(llm_anthropic, "Anthropic Claude")

  Rel(business_user, system, "配置 Agent / 编排工作流 / 查看监控", "HTTPS")
  Rel(it_admin, system, "部署 / 监控 / 系统管理", "HTTPS / SSH")
  Rel(end_user, im_feishu, "咨询问题")
  Rel(end_user, im_dingtalk, "咨询问题")
  Rel(end_user, im_wecom, "咨询问题")
  Rel(end_user, im_slack, "咨询问题")
  Rel(end_user, im_telegram, "咨询问题")
  Rel(im_feishu, system, "消息推送 / 事件回调", "Webhook")
  Rel(im_dingtalk, system, "消息推送 / 事件回调", "Webhook")
  Rel(im_wecom, system, "消息推送 / 事件回调", "Webhook")
  Rel(im_slack, system, "消息推送 / 事件回调", "Webhook")
  Rel(im_telegram, system, "消息推送 / 事件回调", "Webhook")
  Rel(system, llm_ollama, "LLM 推理调用", "HTTP")
  Rel(system, llm_openai, "LLM 推理调用", "HTTP")
  Rel(system, llm_anthropic, "LLM 推理调用", "HTTP")
```

### 2.2 容器视图 (C2)

```mermaid
C4Container
  title Container Diagram — 多 Agent 数字专员协作平台

  Person(user, "用户", "业务人员 / IT 管理员 / 终端用户")
  System_Ext(im_platforms, "IM 平台", "飞书/钉钉/企微/Slack/Telegram")
  System_Ext(llm_providers, "LLM Provider", "Ollama / OpenAI / Anthropic")

  System_Boundary(platform, "多 Agent 数字专员协作平台") {

    Container(web_ui, "Web UI", "React 18 + TypeScript + Ant Design 5 + Vite", "Agent 管理 / 工作流编辑 / 知识库管理 / Dashboard 监控")
    Container(nginx, "Nginx", "反向代理", "静态文件服务 + API 反向代理 + SSL 终止")

    Container(fastapi, "FastAPI Server", "Python FastAPI + uvicorn", "REST API 入口 / SSE 流式端点 / Auth 中间件 / 统一错误处理")

    Container(agent_mgmt_svc, "Agent 管理服务", "Python", "Agent CRUD / 模板管理 / 状态管理")
    Container(workflow_svc, "工作流引擎服务", "Python + ACP", "DAG 执行 / 节点调度 / 上下文传递 / 人工审批")
    Container(knowledge_svc, "知识库管理服务", "Python", "文档上传/切片/索引 / 检索管理")
    Container(chat_svc, "对话管理服务", "Python + SSE", "会话管理 / 流式响应 / 消息历史")
    Container(audit_svc, "审计服务", "Python", "审计日志记录与查询 / 数据保留策略")

    Container(eventbus, "EventBus", "asyncio.Queue", "消息唯一入口 / 发布-订阅 / 事件路由")
    Container(pipeline, "Pipeline Scheduler", "Python AsyncGenerator", "9 阶段 3-Phase 线性消息处理流水线")

    Container(orchestrator, "Runtime Orchestrator", "Python", "Agent 池管理 / 配置映射 / 生命周期管理 / 对话调度")
    Container(acp_server, "ACP Server", "Hermes ACP", "Session 管理 / Agent 间通信 / Permission 请求")

    ContainerDb(sqlite, "SQLite 数据库", "SQLite + SQLAlchemy 2.0 async", "Agent / Workflow / KB / Conversation / AuditLog 等结构化数据")
    ContainerDb(chroma, "Chroma 向量库", "chromadb.PersistentClient", "文档向量存储 / 相似度检索")
    ContainerDb(file_store, "文件存储", "本地文件系统", "上传文档原始文件存储")
    ContainerDb(hermes_db, "Hermes State DB", "JSON / ~/.hermes/", "Agent 会话持久化 / 记忆快照")
  }

  Rel(user, web_ui, "浏览器访问", "HTTPS")
  Rel(web_ui, nginx, "静态资源请求", "HTTP")
  Rel(nginx, fastapi, "API 代理转发", "HTTP", "反向代理 /api/*")

  Rel(im_platforms, fastapi, "消息 Webhook", "HTTPS")
  Rel(fastapi, agent_mgmt_svc, "路由", "同步调用")
  Rel(fastapi, workflow_svc, "路由", "同步调用")
  Rel(fastapi, knowledge_svc, "路由", "同步调用")
  Rel(fastapi, chat_svc, "路由", "同步调用")
  Rel(fastapi, audit_svc, "路由", "同步调用")

  Rel(agent_mgmt_svc, sqlite, "读写 Agent/Model/Toolset 配置", "SQLAlchemy async")
  Rel(workflow_svc, sqlite, "读写 Workflow/Execution", "SQLAlchemy async")
  Rel(knowledge_svc, sqlite, "读写 Knowledge/Document", "SQLAlchemy async")
  Rel(chat_svc, sqlite, "读写 Conversation/Message", "SQLAlchemy async")
  Rel(audit_svc, sqlite, "读写 AuditLog", "SQLAlchemy async")
  Rel(knowledge_svc, chroma, "向量索引与检索", "chromadb API")
  Rel(knowledge_svc, file_store, "文件读写", "文件系统 IO")

  Rel(chat_svc, eventbus, "发布 ChatEvent", "异步消息")
  Rel(fastapi, eventbus, "发布 IM 消息事件", "异步消息")

  Rel(eventbus, pipeline, "消息消费与处理", "异步")
  Rel(pipeline, orchestrator, "Agent 执行调用", "同步调用")
  Rel(orchestrator, sqlite, "读取配置", "SQLAlchemy async")
  Rel(orchestrator, hermes_db, "读写会话状态", "Hermes API")
  Rel(orchestrator, llm_providers, "LLM 推理调用", "HTTP")

  Rel(workflow_svc, acp_server, "工作流编排 (ACP)", "ACP 协议")
  Rel(acp_server, orchestrator, "Agent 节点执行", "会话调用")
```

### 2.3 组件视图 (C3) — Runtime Orchestrator 内部

```mermaid
C4Component
  title Component Diagram — Runtime Orchestrator 内部结构

  System_Boundary(orchestrator, "Runtime Orchestrator") {
    Component(agent_pool, "Agent Pool", "LRU Cache + Idle TTL", "Agent 实例池管理\n最大 128 实例\n懒初始化 + 空闲回收")
    Component(config_mapper, "Config Mapper", "3 层配置映射", "平台配置 → Hermes 三层提示模型\nL1 业务 → L2 平台 → L3 运行时")
    Component(dialog_scheduler, "Dialog Scheduler", "对话调度器", "会话路由 / 消息分派 / 流式响应")
    Component(rrf_engine, "RRF Fusion Engine", "混合检索编排", "Chroma 稠密 + BM25 稀疏 + RRF 融合")

    Component(hermes_instance, "Hermes AIAgent", "hermes.AIAgent", "每个专员 = 独立 AIAgent 实例\n通过池管理")
  }

  System_Ext(pipeline_ext, "Pipeline Scheduler", "9-Stage 3-Phase Linear Model")
  System_Ext(eventbus_ext, "EventBus", "asyncio.Queue")
  System_Ext(sqlite_ext, "SQLite", "Agent / Model / Toolset 配置")
  System_Ext(chroma_ext, "Chroma", "向量库")
  System_Ext(state_ext, "Hermes State DB", "会话持久化")

  Rel(pipeline_ext, dialog_scheduler, "触发 Agent 执行", "经过 Pipeline 调度")
  Rel(dialog_scheduler, agent_pool, "获取/创建 AIAgent", "")
  Rel(dialog_scheduler, config_mapper, "获取配置映射", "")
  Rel(agent_pool, hermes_instance, "管理 Agent 实例生命周期", "创建/获取/回收/驱逐")
  Rel(dialog_scheduler, rrf_engine, "触发 RAG 检索", "")
  Rel(config_mapper, sqlite_ext, "读取 Agent/Model/Toolset", "SQLAlchemy async")
  Rel(agent_pool, sqlite_ext, "持久化池状态", "")
  Rel(agent_pool, state_ext, "会话持久化/恢复", "Hermes API")
  Rel(rrf_engine, chroma_ext, "向量检索", "Chroma API")
  Rel(eventbus_ext, pipeline_ext, "消息事件推送", "异步消息")
```

---

## 3. 分层架构详解

### 3.1 四层架构总览

```
┌──────────────────────────────────────────────────────────────────┐
│                   Frontend (React 18 + Ant Design 5)              │
│  Dashboard │ Agent 管理 │ 工作流编辑 │ 知识库 │ 设置             │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  API Client (ky) │ Zustand Stores │ React Flow │ SSE Chat │   │
│  └────────────────────────────────────────────────────────────┘   │
├──────────────────────────────────────────────────────────────────┤
│               Management API (Python FastAPI)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────┐ │
│  │ Agent    │ │ Workflow │ │Knowledge │ │  Chat   │ │ Audit │ │
│  │ CRUD     │ │ Engine   │ │  Mgmt    │ │  SSE    │ │  Log  │ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └───────┘ │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  Auth (Bearer Token) │ Error Handler │ CORS │ Rate Limit  │   │
│  └────────────────────────────────────────────────────────────┘   │
├──────────────────────────────────────────────────────────────────┤
│            Runtime Orchestration (Python asyncio)                 │
│  ┌────────────┐  ┌──────────────┐  ┌────────────────────────┐   │
│  │  EventBus  │  │   Pipeline   │  │  Agent Pool (LRU+TTL)  │   │
│  │asyncio.Queue│  │ 3-Phase 9-Stage│  │  Config Mapper         │   │
│  └────────────┘  └──────────────┘  └────────────────────────┘   │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  ACP Server │ RRF Fusion │ Hermes AIAgent (embedded lib)  │   │
│  └────────────────────────────────────────────────────────────┘   │
├──────────────────────────────────────────────────────────────────┤
│                     Storage Layer                                 │
│  ┌───────┐  ┌────────┐  ┌──────────┐  ┌────────────────────┐   │
│  │SQLite │  │ Chroma │  │Hermes DB │  │  File Storage      │   │
│  │ 业务  │  │ 向量   │  │ 会话/记忆│  │ 文档文件           │   │
│  └───────┘  └────────┘  └──────────┘  └────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

### 3.2 各层职责与约束

| 层 | 目录 | 职责 | 不允许的操作 |
|----|------|------|-------------|
| **Frontend** | `frontend/src/` | UI 渲染、用户交互、SSE 流式消费、状态管理 | 直接访问数据库、调用 LLM |
| **Management API** | `backend/src/api/` | 参数解析、请求验证、响应序列化、路由分发 | 业务逻辑、数据库查询、外部服务调用 |
| **Runtime Orchestration** | `backend/src/core/` + `backend/src/ai/` | Agent 生命周期、Pipeline 调度、RAG 检索、配置映射 | 直接暴露 HTTP 端点（通过 API 层调用） |
| **Storage** | `backend/src/models/` + `backend/src/database.py` | 数据持久化、向量检索、文件存储 | 业务逻辑 |

### 3.3 模块依赖方向

```
src/api/ ──→ src/ ──→ src/ai/
   │                     │
   ▼                     ▼
src/services/     src/pipeline/
   │                     │
   ▼                     ▼
src/models/ ◄──── src/ai/
(ORM 定义)      (RAG 引擎 / Agent 池)
```

依赖规则：
- `api/` → `services/` → `models/` （同步调用链路）
- `api/` → `pipeline/` → `ai/` （消息处理链路）
- 禁止反向依赖：`models/` 不得引用 `api/` 或 `services/`
- 禁止循环依赖：`pipeline/` 不得引用 `api/`

---

## 4. 核心组件设计

### 4.1 Pipeline (3-Phase 线性模型) + EventBus

#### 4.1.1 整体架构

```mermaid
flowchart TB
    subgraph Sources["消息来源"]
        WEB[Web UI 消息]
        IM[IM 平台消息\n飞书/钉钉/企微等]
        API[API 调用]
    end

    subgraph EventBus["EventBus (asyncio.Queue)"]
        Q[统一消息队列]
        DISPATCH[dispatch 循环\nasyncio.create_task]
    end

    subgraph Pipeline["Pipeline Scheduler (3-Phase 线性模型)"]
        S1[Stage 1: RateLimit\n限流检查]
        S2[Stage 2: InputFilter\nPrompt 注入检测]
        S3[Stage 3: IntentRouter\n意图路由]
        S4[Stage 4: RAGRetrieval\n混合检索]
        S5[Stage 5: AgentExecute\nHermes AIAgent 调用]
        S6[Stage 6: OutputFilter\n敏感信息脱敏]
        S7[Stage 7: CitationInject\n引用来源注入]
        S8[Stage 8: AuditLog\n审计日志]
        S9[Stage 9: Respond\nSSE 响应]
    end

    subgraph Storage["数据存储"]
        SQL[(SQLite)]
        CHROMA[(Chroma)]
        HDB[(Hermes State DB)]
    end

    WEB --> Q
    IM --> Q
    API --> Q
    Q --> DISPATCH
    DISPATCH --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 ----> CHROMA
    S4 --> S5
    S5 --> S6
    S6 --> S7
    S7 --> S8
    S8 --> SQL
    S8 --> S9
```

#### 4.1.2 EventBus 设计（v2: 带背压控制）

```python
# backend/src/pipeline/event_bus.py
# 核心设计：asyncio.Queue + Semaphore 背压 + 死信队列 + 连接追踪

class OverflowDeadLetterQueue:
    """溢出死信队列 — 记录被丢弃的事件"""
    def __init__(self):
        self.dropped: list[tuple[datetime, PipelineEvent]] = []

    def record(self, event: PipelineEvent, reason: str) -> None:
        self.dropped.append((datetime.utcnow(), event))
        logger.warning(f"DLQ: Dropped event {event.event_id} for agent {event.target_agent_id}: {reason}")
        if len(self.dropped) > 1000:
            self.dropped = self.dropped[-1000:]

class PipelineExecutionLimiter:
    """Pipeline 执行并发限制器（Semaphore 封装）"""
    def __init__(self, max_concurrent: int = 10):
        self._semaphore = asyncio.Semaphore(max_concurrent)

    async def __aenter__(self):
        await self._semaphore.acquire()
        return self

    async def __aexit__(self, *args):
        self._semaphore.release()

    @property
    def utilization(self) -> float:
        total = self._semaphore._bound
        used = total - self._semaphore._value
        return used / total if total > 0 else 0.0

class EventBus:
    """
    平台唯一消息入口（带背压控制）。

    改进点（v2）：
    - Semaphore 限流：最大 10 个并发 Pipeline 执行
    - publish() 带超时：满队列时等待 5s 后进入死信队列
    - OverflowDeadLetterQueue：记录被丢弃的事件
    - 活跃连接跟踪：支持按 connection_id 取消关联的 Pipeline 任务
    """

    def __init__(self):
        self._queue: asyncio.Queue[PipelineEvent] = asyncio.Queue(maxsize=1024)
        self._scheduler_mapping: dict[str, PipelineScheduler] = {}
        self._running = False
        self._dlq = OverflowDeadLetterQueue()
        self._limiter = PipelineExecutionLimiter(max_concurrent=10)
        self._active_connections: dict[str, set[str]] = {}  # conn_id -> {event_ids}

    async def publish(self, event: PipelineEvent, timeout: float = 5.0) -> bool:
        """发布事件（返回 True=入队成功, False=进入死信队列）"""
        try:
            await asyncio.wait_for(self._queue.put(event), timeout=timeout)
            return True
        except (asyncio.TimeoutError, asyncio.QueueFull):
            self._dlq.record(event, "queue_full")
            return False

    async def dispatch(self) -> None:
        """事件分发循环（带 Semaphore 限流）"""
        self._running = True
        while self._running:
            event = await self._queue.get()
            scheduler = self._scheduler_mapping.get(event.target_agent_id)
            if not scheduler:
                self._dlq.record(event, "no_scheduler_found")
                continue
            asyncio.create_task(self._run_pipeline(scheduler, event))

    async def _run_pipeline(self, scheduler: PipelineScheduler, event: PipelineEvent) -> None:
        """带 Semaphore 和连接追踪的 Pipeline 执行"""
        async with self._limiter:
            conn_id = event.connection_id
            if conn_id:
                self._active_connections.setdefault(conn_id, set()).add(event.event_id)
            try:
                await scheduler.execute(event)
            finally:
                if conn_id:
                    self._active_connections.get(conn_id, set()).discard(event.event_id)

    async def cancel_connection(self, connection_id: str) -> int:
        """取消指定连接的所有活跃任务（客户端断开时调用）"""
        event_ids = self._active_connections.pop(connection_id, set())
        logger.info(f"Cancelling {len(event_ids)} events for connection {connection_id}")
        return len(event_ids)

    async def shutdown(self) -> None:
        """优雅关闭：等待队列清空"""
        self._running = False
        while not self._queue.empty():
            await asyncio.sleep(0.1)
```

| 属性 | 值 |
|------|-----|
| Queue 类型 | `asyncio.Queue` |
| 最大容量 | 1024 事件 |
| 并发上限 | Semaphore(max=10) 控制并发 Pipeline 执行数 |
| 队列满策略 | publish() 等待 5s → 超时进入 OverflowDeadLetterQueue |
| 路由依据 | `event.target_agent_id` → `PipelineScheduler` |
| 连接追踪 | connection_id → {event_ids}，支持按连接取消 |
| 死信队列 | 内存中保留最近 1000 条丢弃记录 |

#### 4.1.3 Pipeline 3-Phase 线性调度器

```python
# backend/src/pipeline/scheduler.py
# 3-Phase 线性调度器（替代递归 AsyncGenerator Onion 模型）

class PipelineScheduler:
    """
    3-Phase 线性消息处理调度器。

    执行顺序：
      Phase 1: Pre-stages (1-4) — 按序串行执行
      Phase 2: Stage 5 (AgentExecute) — 独立执行，唯一支持 AsyncGenerator yield
      Phase 3: Post-stages (6-9) — 按序串行执行

    设计考量：
    - 线性执行，无递归调用，调试友好
    - 9 个 Stage 中只有 Stage 5 需要 pre/post 分离，无需全员 Onion
    - _run_stage() 处理普通 Stage（None 返回），_run_agent_stage() 处理 yield
    - 保留短路、超时、熔断全部机制
    """

    def __init__(self):
        self._stages: list[Stage] = []
        self._stage_failures: dict[str, int] = {}
        self._circuit_breakers: dict[str, datetime] = {}

    def register_stages(self, stages: list[Stage]) -> None:
        self._stages = stages

    async def execute(self, event: PipelineEvent, timeout: float = 60.0) -> None:
        """执行消息处理流水线（带总体超时）"""
        try:
            await asyncio.wait_for(self._execute_internal(event), timeout=timeout)
        except asyncio.TimeoutError:
            logger.error(f"Pipeline execution timeout for event {event.event_id}")

    async def _execute_internal(self, event: PipelineEvent) -> None:
        """3-Phase 线性执行"""
        phase_1_end = 4   # Stage 0-3 = Pre (RateLimit, InputFilter, IntentRouter, RAGRetrieval)
        phase_2_end = 5   # Stage 4 = AgentExecute

        # Phase 1: Pre-stages (1-4)
        for i in range(0, phase_1_end):
            if event.is_stopped():
                break
            await self._run_stage(i, event)

        # Phase 2: AgentExecute (Stage 5) — 唯一支持 yield
        if not event.is_stopped():
            await self._run_agent_stage(phase_1_end, event)

        # Phase 3: Post-stages (6-9)
        for i in range(phase_2_end + 1, len(self._stages)):
            if event.is_stopped():
                break
            await self._run_stage(i, event)

    async def _run_stage(self, index: int, event: PipelineEvent) -> None:
        """执行单个普通 Stage（同步/None 返回）"""
        stage = self._stages[index]
        stage_name = type(stage).__name__

        if self._is_circuit_open(stage_name):
            logger.warning(f"Stage {stage_name} 已熔断，跳过")
            return

        try:
            result = await asyncio.wait_for(stage.process(event), timeout=stage.timeout)
            self._stage_failures.pop(stage_name, None)
        except asyncio.TimeoutError:
            self._record_failure(stage_name)
            logger.error(f"Stage {stage_name} 超时 ({stage.timeout}s)")
        except Exception as e:
            self._record_failure(stage_name)
            logger.exception(f"Stage {stage_name} 异常: {e}")

    async def _run_agent_stage(self, index: int, event: PipelineEvent) -> None:
        """
        执行 Agent Stage（唯一支持 AsyncGenerator yield 的 Stage）。

        yield 前 = Agent 调用（Phase 2 前半段，LLM 流式输出）
        yield 后 = Agent 调用完成恢复（Phase 2 后半段，结果后处理）
        """
        stage = self._stages[index]
        stage_name = type(stage).__name__

        if self._is_circuit_open(stage_name):
            logger.warning(f"Stage {stage_name} 已熔断，跳过")
            return

        try:
            coroutine = stage.process(event)
            if isinstance(coroutine, AsyncGenerator):
                async for _ in asyncio.wait_for(coroutine, timeout=stage.timeout):
                    pass  # yield 恢复点
            else:
                await asyncio.wait_for(coroutine, timeout=stage.timeout)
            self._stage_failures.pop(stage_name, None)
        except asyncio.TimeoutError:
            self._record_failure(stage_name)
        except Exception as e:
            self._record_failure(stage_name)
```

#### 4.1.4 Stage 基类与注册机制

```python
# backend/src/pipeline/stage.py

# 全局 Stage 注册表
registered_stages: list[type[Stage]] = []

def register_stage(cls):
    """Stage 注册装饰器"""
    registered_stages.append(cls)
    return cls

class Stage(ABC):
    """Stage 基类 — 所有 Pipeline Stage 必须继承此类"""

    async def initialize(self, ctx: PipelineContext) -> None:
        """Stage 初始化（可选重写）"""

    @abstractmethod
    async def process(self, event: PipelineEvent) -> None | AsyncGenerator[None, None]:
        """
        消息处理。

        两种模式：
        1. 返回 None：同步执行（大部分 Stage 用此模式）
        2. yield：仅在 AgentExecuteStage 中使用，yield 前为 Agent 调用，yield 后为调用完成恢复
        """
        ...

class PipelineEvent:
    """Pipeline 事件上下文 — 在 Stage 之间传递"""
    event_id: str              # 事件唯一 ID
    message: str               # 用户消息
    conversation_id: str       # 会话 ID
    target_agent_id: str       # 目标 Agent ID
    knowledge_base_ids: list[str]  # 绑定知识库 ID 列表
    connection_id: str | None = None  # SSE 连接 ID（用于背压断开取消）

    # Stage 间共享状态
    execution_result: AgentResult | None = None  # Agent 执行结果（由 Stage 5 填充）
    rag_results: list[RAGResult] | None = None   # RAG 检索结果（由 Stage 4 填充）
    citations: list[Citation] | None = None       # 引用来源（由 Stage 7 填充）
    confidence: float | None = None              # 置信度（由 Stage 5 填充）

    # 控制字段
    _stopped: bool = False                        # 短路标记

    def stop_propagation(self):
        """停止后续 Stage 执行"""
        self._stopped = True

    def is_stopped(self) -> bool:
        return self._stopped
```

#### 4.1.5 9 阶段详情

| # | Stage | 前置/后置 | 职责 | 超时 | 熔断阈值 | 对应功能 |
|---|-------|-----------|------|------|---------|---------|
| 1 | **RateLimitStage** | 前置 | 基于 IP/Agent ID 的请求频率限制，默认 60 req/min | 5s | 3 | — |
| 2 | **InputFilterStage** | 前置 | Prompt 注入检测（规则+LLM 双重检测）、敏感词过滤 | 5s | 3 | F29 |
| 3 | **IntentRouterStage** | 前置 | 根据消息内容路由到目标 Agent（多 Agent 场景） | 10s | 3 | F28 |
| 4 | **RAGRetrievalStage** | 前置 | Chroma + BM25 + RRF 混合检索 | 30s | 3 | AC3 |
| 5 | **AgentExecuteStage** | 前后置 | 调用 Hermes AIAgent.run_conversation() | 60s | 3 | 核心 |
| 5b | **ConfidenceRouterStage** | 后置 | 置信度检查 + 滞后区间 + 转人工决策 | 5s | 3 | §3.8 |
| 6 | **OutputFilterStage** | 后置 | PII 脱敏（手机号/身份证/银行卡/API Key）、代码安全检查 | 5s | 3 | F30 |
| 7 | **CitationInjectStage** | 后置 | 注入引用来源标记 `[来源: 文档名 第N段]` | 5s | 3 | F31 |
| 8 | **AuditLogStage** | 后置 | 记录输入/输出/Token 用量/耗时/置信度。通过 AuditBatchWriter 异步入队，后台每 500ms/50 条批量写入 SQLite | 5s | 3 | F21 |
| 9 | **RespondStage** | 后置 | SSE 事件流发送回客户端（含 event_id 生成，5s 发送超时控制背压） | 30s | 3 | — |

#### 4.1.6 Pipeline 执行序列示例

```mermaid
sequenceDiagram
  participant Client as Web UI / IM
  participant EB as EventBus
  participant PL as Pipeline Scheduler
  participant RL as RateLimit
  participant IF as InputFilter
  participant IR as IntentRouter
  participant RAG as RAGRetrieval
  participant AE as AgentExecute
  participant OF as OutputFilter
  participant CI as CitationInject
  participant AL as AuditLog
  participant RS as Respond

  Client->>EB: publish(event)
  EB->>PL: dispatch()
  PL->>RL: process()
  RL-->>PL: yield (通过)
  PL->>IF: process()
  IF-->>PL: yield (通过)
  PL->>IR: process()
  IR-->>PL: yield (通过)
  PL->>RAG: process()
  Note over RAG: Chroma + BM25 + RRF
  RAG-->>PL: yield (检索完成)
  PL->>AE: process()
  Note over AE: Hermes AIAgent.run_conversation()
  AE-->>PL: yield (Agent 执行完成)

  PL->>OF: process() [后置阶段]
  OF-->>PL: 完成
  PL->>CI: process()
  CI-->>PL: 完成
  PL->>AL: process()
  AL-->>PL: 完成
  PL->>RS: process()
  RS-->>PL: 完成

  PL-->>EB: 执行完成
  EB-->>Client: SSE 响应
```

### 4.2 Agent Runner 策略模式

#### 4.2.1 抽象接口

```python
# backend/src/ai/runner/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, AsyncGenerator, Callable, Generic, TypeVar

# ── 状态机 ──
class AgentStatus(Enum):
    IDLE = auto()       # 初始状态
    ACTIVE = auto()     # 正在执行
    COMPLETED = auto()  # 正常完成
    FAILED = auto()     # 执行异常

# ── 运行时上下文 ──
TContext = TypeVar("TContext")

@dataclass
class RunnerContext(Generic[TContext]):
    agent_config: dict[str, Any]
    user_message: str = ""

# ── 生命周期钩子 ──
@dataclass
class RunnerHooks:
    on_start: Callable | None = None
    on_token: Callable | None = None
    on_finish: Callable | None = None
    on_error: Callable | None = None

# ── 响应事件单元 ──
@dataclass
class RunnerEvent:
    type: str       # "token" | "tool_invoke" | "completed" | "error"
    content: str = ""

# ── 抽象基类 ──
class AgentRunner(ABC, Generic[TContext]):
    """Agent 执行引擎基类 — 策略模式。"""

    @abstractmethod
    async def mount(
        self,
        context: RunnerContext[TContext],
        hooks: RunnerHooks | None = None,
    ) -> None:
        """挂载 Agent 执行引擎到上下文（必须在 execute_turn 前调用）"""

    @abstractmethod
    async def execute_turn(self) -> AsyncGenerator[RunnerEvent, None]:
        """执行单轮 Agent 处理（LLM 调用 → 工具调用 → 返回）"""

    @abstractmethod
    async def run_to_completion(
        self,
        max_rounds: int = 25,
    ) -> AsyncGenerator[RunnerEvent, None]:
        """执行完整对话直至 Agent 结束"""

    @abstractmethod
    def snapshot(self) -> AgentStatus:
        """查询当前生命周期状态（IDLE / ACTIVE / COMPLETED / FAILED）"""

    @abstractmethod
    def collect_output(self) -> str | None:
        """获取最终 LLM 回复"""
```

#### 4.2.2 Runner 实现映射

| Runner | `runner_type` | 后端 | 适用场景 |
|--------|--------------|------|---------|
| **HermesAgentRunner** | `"hermes"` | Vendored Hermes AIAgent（默认） | 标准单 Agent 对话、角色化 AI 专员 |
| **DifyAgentRunner** | `"dify"` | Dify API | 使用 Dify 工作流/Agent 的场景 |
| **CozeAgentRunner** | `"coze"` | Coze API | 使用 Coze Bot 的场景 |

#### 4.2.3 Agent 池管理（v2: 多用户并发隔离）

```python
# backend/src/ai/agent_pool.py

@dataclass
class PoolKey:
    """Agent 池键 — (agent_id, conversation_id) 确保每个对话独立实例"""
    agent_id: str
    conversation_id: str

    def __hash__(self) -> int:
        return hash((self.agent_id, self.conversation_id))

class PooledAgent:
    """池化 Agent 包装"""
    agent: AIAgent
    agent_id: str
    conversation_id: str
    last_used: datetime
    created_at: datetime
    is_stale: bool = False

class AgentPool:
    """
    Agent 实例池（v2: 多用户并发隔离）。

    键策略：
    - Pool 键 = (agent_id, conversation_id)
    - 每个对话获得独立的 AIAgent 实例，状态相互隔离
    - 同一 Agent 的不同对话不共享实例

    容量策略：
    - MAX_CONVERSATIONS_PER_AGENT: 每个 Agent 最大并发对话数（默认 5）
    - MAX_TOTAL_INSTANCES: 全局最大实例数（默认 128）
    - LRU 淘汰：超出容量时淘汰最久未使用的实例
    - Idle TTL：实例闲置超时后自动回收（默认 1 小时）

    清理策略：
    - stale_conversation_cleanup: 定期扫描清理过期对话（每 5 分钟）
    - MAX_CONVERSATION_DURATION: 单次对话最大时长（默认 24 小时）
    """

    MAX_TOTAL_INSTANCES = 128
    MAX_CONVERSATIONS_PER_AGENT = 5
    IDLE_TTL = timedelta(hours=1)
    STALE_CLEANUP_INTERVAL = timedelta(minutes=5)
    MAX_CONVERSATION_DURATION = timedelta(hours=24)

    def __init__(self):
        self._pool: OrderedDict[PoolKey, PooledAgent] = OrderedDict()
        self._cleanup_task: asyncio.Task | None = None

    async def get_or_create(
        self,
        agent_id: str,
        conversation_id: str,
        config: AgentConfig,
    ) -> AIAgent:
        """获取或创建 Agent 实例（按 agent_id + conversation_id 键）"""
        key = PoolKey(agent_id, conversation_id)
        if key in self._pool:
            pooled = self._pool[key]
            pooled.last_used = datetime.utcnow()
            self._pool.move_to_end(key)
            return pooled.agent
        # 检查 per-agent 并发限制
        agent_keys = [k for k in self._pool if k.agent_id == agent_id]
        if len(agent_keys) >= self.MAX_CONVERSATIONS_PER_AGENT:
            await self._evict(agent_keys[0])
        # 检查全局限制
        if len(self._pool) >= self.MAX_TOTAL_INSTANCES:
            await self._evict(next(iter(self._pool)))
        # 创建新实例
        agent = await self._create_agent(config)
        self._pool[key] = PooledAgent(agent=agent, ...)
        return agent

    async def cleanup_stale(self) -> int:
        """清理过期对话（定期后台任务，每 5 分钟执行）"""
        now = datetime.utcnow()
        stale = [k for k, p in self._pool.items()
                 if now - p.last_used > self.IDLE_TTL
                 or now - p.created_at > self.MAX_CONVERSATION_DURATION]
        for key in stale:
            await self._evict(key)
        return len(stale)

    async def recycle(self, agent_id: str, conversation_id: str) -> None:
        key = PoolKey(agent_id, conversation_id)
        if key in self._pool:
            await self._evict(key)

    async def _evict(self, key: PoolKey) -> None:
        pooled = self._pool.pop(key, None)
        if pooled:
            try:
                await pooled.agent.cleanup()
            except Exception:
                logger.warning(f"Failed to cleanup agent {key}")
```

#### 4.2.4 3 层配置映射

```
L1 业务层 (Agent 表单)
├── role_description    ──→ Hermes 系统提示 identity 层
├── system_prompt       ──→ Hermes 系统提示 volatile 层
├── knowledge_base_ids  ──→ Hermes system_message 参数
│
L2 平台层 (ModelProfile / ToolsetProfile)
├── provider            ──→ Hermes provider 参数
├── model               ──→ Hermes model 参数
├── base_url/api_key    ──→ Hermes provider 初始化参数
├── enabled_toolsets    ──→ Hermes ToolRegistry 配置
└── guardrails_config   ──→ Hermes 护栏配置
│
L3 Hermes 运行时层 (hermes_config JSON) — 由 HermesConfig Pydantic Schema 验证
├── max_iterations      (int, 1-100, default=25)       ──→ AIAgent 构造函数
├── tool_delay          (float, 0-10, default=0.5)     ──→ AIAgent 构造函数
├── context_engine      (str | None, optional)         ──→ AIAgent 构造函数
├── max_tokens          (int, 1-128000, optional)      ──→ AIAgent 构造函数
├── temperature         (float, 0-2, optional)         ──→ AIAgent 构造函数
├── top_p               (float, 0-1, optional)         ──→ AIAgent 构造函数
└── [所有其他字段被 extra="forbid" 拒绝 — 区分大小写]

配置验证端点：POST /api/v1/agents/{id}/validate-config
```

### 4.3 RAG 引擎 (Dense + Sparse + RRF)

#### 4.3.1 混合检索架构

```mermaid
flowchart TB
    QUERY[用户查询]
    QUERY --> DENSE[稠密检索\nChroma 向量相似度]
    QUERY --> SPARSE[稀疏检索\nSQLite FTS5 + BM25]

    DENSE --> DENSE_RESULT[Top-K 语义相似结果]
    SPARSE --> SPARSE_RESULT[Top-K 关键词命中结果]

    DENSE_RESULT --> RRF[RRF 融合\nscore = sum(1/(k + rank))  k=60]
    SPARSE_RESULT --> RRF

    RRF --> FUSED[融合排序结果 Top-N]
    FUSED --> RERANK{可选重排序？}
    RERANK -->|是| RERANKER[RerankProvider]
    RERANKER --> FINAL[最终 Top-N 结果]
    RERANK -->|否| FINAL

    FINAL --> INJECT[注入 Agent 上下文\nsystem_message]
```

#### 4.3.2 核心实现

```python
# backend/src/ai/rag_engine.py

class RAGEngine:
    """
    混合检索引擎：Chroma (dense) + BM25 (sparse) + RRF 融合。
    """

    def __init__(self, chroma_client: chromadb.PersistentClient):
        self.chroma_client = chroma_client
        self.bm25_indexes: dict[str, BM25Index] = {}  # kb_id → BM25 索引
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    async def retrieve(
        self,
        query: str,
        knowledge_base_ids: list[str],
        top_k: int = 10,
        top_n: int = 5,
    ) -> list[RAGResult]:
        """双路检索 + RRF 融合"""
        # Step 1: 稠密检索
        dense_results = await self._dense_retrieve(query, knowledge_base_ids, top_k)

        # Step 2: 稀疏检索
        sparse_results = await self._sparse_retrieve(query, knowledge_base_ids, top_k)

        # Step 3: RRF 融合
        fused = self._reciprocal_rank_fusion(dense_results, sparse_results, k=60)

        # Step 4: 取 Top-N
        return fused[:top_n]

    def _dense_retrieve(self, query: str, kb_ids: list[str], top_k: int) -> list[RAGResult]:
        """Chroma 向量检索"""
        query_emb = self.embedding_model.encode(query)
        results = self.chroma_client.query(
            query_embeddings=[query_emb],
            n_results=top_k,
            filter={"knowledge_base_id": {"$in": kb_ids}},
        )
        return [RAGResult(id=r["id"], score=r["distance"], text=r["text"]) for r in results]

    async def _sparse_retrieve(self, query: str, kb_ids: list[str], top_k: int) -> list[RAGResult]:
        """BM25 关键词检索（主路径 SQLite FTS5，回退 rank_bm25）"""
        results = []
        for kb_id in kb_ids:
            bm25 = self.bm25_indexes.get(kb_id)
            if not bm25:
                continue
            scores = bm25.get_scores(tokenize(query))
            # 取 Top-K
            top_indices = np.argsort(scores)[-top_k:][::-1]
            results.extend([bm25.docs[i] for i in top_indices])
        return results

    def _reciprocal_rank_fusion(
        self,
        dense: list[RAGResult],
        sparse: list[RAGResult],
        k: int = 60,
    ) -> list[RAGResult]:
        """
        RRF 融合（约 50 行核心代码）。
        score(doc) = sum(1 / (k + rank_i(doc)))
        """
        scores: dict[str, float] = {}
        doc_map: dict[str, RAGResult] = {}

        for rank, doc in enumerate(dense):
            scores[doc.id] = scores.get(doc.id, 0) + 1 / (k + rank + 1)
            doc_map[doc.id] = doc

        for rank, doc in enumerate(sparse):
            scores[doc.id] = scores.get(doc.id, 0) + 1 / (k + rank + 1)
            doc_map[doc.id] = doc

        ranked = sorted(scores.items(), key=lambda x: -x[1])
        return [doc_map[doc_id] for doc_id, _ in ranked]
```

#### 4.3.3 文档处理 Pipeline

```python
# backend/src/ai/document_processor.py

class DocumentProcessor:
    """
    文档处理 Pipeline：上传 → 解析 → 切片 → 嵌入 → 索引。

    支持格式：PDF (PyMuPDF) / DOCX (python-docx) / TXT / MD / CSV (pandas)
    切片策略：固定大小 512 tokens，overlap 64 tokens
    嵌入模型：all-MiniLM-L6-v2 (Sentence-Transformers)
    """

    CHUNK_SIZE = 512
    CHUNK_OVERLAP = 64
    MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB

    async def process_document(self, document_id: str, file_path: str, kb_id: str) -> int:
        """处理文档：解析 → 切片 → 嵌入 → 索引，返回切片数"""
        # 1. 解析原始文档
        text = self._parse_file(file_path)

        # 2. 文本切片
        chunks = self._split_text(text)

        # 3. 生成 Embedding
        embeddings = self.embedding_model.encode(chunks)

        # 4. 写入 Chroma
        self.chroma_client.add(
            embeddings=embeddings.tolist(),
            metadatas=[{"kb_id": kb_id, "doc_id": document_id}],
            ids=[f"{document_id}_chunk_{i}" for i in range(len(chunks))],
        )

        # 5. 更新 BM25 索引
        self._update_bm25_index(kb_id, chunks)

        return len(chunks)
```

#### 4.3.4 检索结果格式

```json
{
  "results": [
    {
      "chunk_id": "doc_abc_chunk_3",
      "text": "A 产品最大负载为 1000kg，工作温度范围 -20°C 到 60°C...",
      "score": 0.92,
      "source": {
        "doc_name": "产品规格书.pdf",
        "paragraph": "第 3 页-负载参数",
        "kb_name": "产品知识库"
      }
    }
  ],
  "metrics": {
    "dense_latency_ms": 85,
    "sparse_latency_ms": 120,
    "fusion_latency_ms": 2,
    "total_latency_ms": 207
  }
}
```

### 4.4 多通道 Gateway 架构

```mermaid
flowchart TB
    subgraph IM["IM 平台层"]
        FS[飞书 Webhook]
        DT[钉钉 Webhook]
        WC[企微 Webhook]
        SL[Slack Webhook]
        TG[Telegram Webhook]
    end

    subgraph ADAPTER["Hermes Gateway 适配器层"]
        A_FS[FeishuAdapter]
        A_DT[DingtalkAdapter]
        A_WC[WeComAdapter]
        A_SL[SlackAdapter]
        A_TG[TelegramAdapter]
    end

    subgraph ROUTER["路由策略"]
        FIXED[固定绑定\n1 通道 → 1 Agent]
        INTENT[意图路由\nLLM 分类目标 Agent]
        MENTION[@提及路由\n群聊 @指定 Agent]
    end

    subgraph CORE["核心处理"]
        EB[EventBus]
        PL[Pipeline Scheduler]
        ORCH[Runtime Orchestrator]
    end

    subgraph RESP["响应"]
        SEND[响应发送器]
    end

    FS --> A_FS
    DT --> A_DT
    WC --> A_WC
    SL --> A_SL
    TG --> A_TG

    A_FS --> ROUTER
    A_DT --> ROUTER
    A_WC --> ROUTER
    A_SL --> ROUTER
    A_TG --> ROUTER

    ROUTER --> EB
    EB --> PL
    PL --> ORCH
    ORCH --> SEND

    SEND -->|回复| A_FS
    SEND -->|回复| A_DT
    SEND -->|回复| A_WC
    SEND -->|回复| A_SL
    SEND -->|回复| A_TG
```

**路由策略实现**：

| 策略 | 配置方式 | 匹配规则 | 性能开销 |
|------|---------|---------|---------|
| **固定绑定** | `channel_bindings` 表 | 直接查表，O(1) | < 1ms |
| **意图路由** | LLM 分类 | 调用 LLM 判断消息意图，匹配目标 Agent | ~200-500ms |
| **@提及路由** | 消息文本解析 | 正则提取 `@AgentName`，匹配 Agent 名称 | < 10ms |

#### 4.4.1 Gateway Manager 架构

Gateway Manager 是所有 IM 平台连接的控制中心，负责统一管理各平台网关的生命周期。

```python
# 核心数据结构
@dataclass
class GatewayState:
    feishu: Optional[FeishuGateway]
    dingtalk: Optional[DingtalkGateway]
    wecom: Optional[WeComGateway]
    slack: Optional[SlackGateway]
    telegram: Optional[TelegramGateway]
    session_mapping: SessionMapping     # 全局 session 映射
    config: ChannelsConfig              # 统一配置容器
```

**生命周期方法：**
| 方法 | 说明 | 触发时机 |
|------|------|---------|
| `start(platform)` | 启动特定平台网关 | 用户操作 / 自动启动 |
| `stop(platform)` | 停止特定平台网关 | 用户操作 / 配置变更 |
| `restart(platform)` | 重启特定平台网关 | 配置保存后 |
| `test_credentials(platform)` | 测试平台凭证有效性 | 配置保存前 |
| `health_check(platform)` → status | 查询当前连接状态 | 前端轮询 / keep-alive |
| `start_enabled()` | 启动所有已启用的网关 | 应用启动时 |
| `keep_alive()` | 定时检查，自动重连断开的网关 | 定时任务（每 30s） |
| `stop_all()` | 停止所有网关，清理资源 | 应用关闭 / workspace 切换 |

参考实现：TeamClaw [GatewayState](.teamclaw-main/src-tauri/src/commands/gateway/mod.rs) — 6 个可选网关实例 + shared_session_mapping。

#### 4.4.2 统一配置模型

```python
class ChannelsConfig(BaseModel):
    """顶层配置容器，每个平台可选"""
    feishu: Optional[FeishuConfig] = None
    dingtalk: Optional[DingtalkConfig] = None
    wecom: Optional[WeComConfig] = None
    slack: Optional[SlackConfig] = None
    telegram: Optional[TelegramConfig] = None

class FeishuConfig(BaseModel):
    enabled: bool = False
    app_id: str = ""
    app_secret: str = ""          # Fernet 加密
    chats: dict[str, ChatRule] = {}  # chat_id → 规则

class ChatRule(BaseModel):
    allow: bool = True
    users: list[str] = []         # 空 = 允许所有人
```

参考实现：TeamClaw [config.rs](.teamclaw-main/src-tauri/crates/teamclaw-gateway/src/config.rs) — `ChannelsConfig` + 各平台独立配置类型。

#### 4.4.3 Gateway 状态机

每个平台网关遵循统一状态机：

```
disconnected ──start()──→ connecting ──→ connected
                   ↑                        │
                   │                    disconnect
                   │                        │
                   └── reconnect() ←── error ←┘
```

- **自动重连**：指数退避（1s → 2s → 4s → 60s max），仅在非认证错误时重连
- **状态暴露**：每个网关实时暴露 status + error_message 供前端展示
- **Graceful Shutdown**：oneshot channel 信号 → 关闭连接 → 清理 session 映射

参考实现：TeamClaw [feishu.rs:445-545](.teamclaw-main/src-tauri/crates/teamclaw-gateway/src/feishu.rs#L445-L545) — `FeishuGateway::start()/stop()` + 重连循环。

#### 4.4.4 Session 映射机制

采用 `{platform}:{chat_id}` 双段 key，将 IM 平台的会话映射到 Agent 内部的 conversation session：

```
feishu:oc_xxxxx      → session_id_abc
wecom:dm:userid      → session_id_def
slack:C01234         → session_id_ghi
```

**核心接口：**
```python
class SessionMapping:
    async def get_session(self, key: str) -> Optional[str]
    async def set_session(self, key: str, session_id: str)
    async def remove_session(self, key: str)
    async def get_model_preference(self, key: str) -> Optional[str]
    async def set_model_preference(self, key: str, model_id: str)
    async def clear_by_platform(self, platform: str)
```

**支持独立模型选择**：不同群聊/私聊可以使用不同的 LLM 模型，通过 `/model` 命令按 session 切换。

参考实现：TeamClaw [session.rs](.teamclaw-main/src-tauri/crates/teamclaw-gateway/src/session.rs) — `SessionMapping` + 持久化。

#### 4.4.5 消息处理流水线

每条 IM 消息的完整处理链路：

```
1. WebSocket/Webhook 接收消息
       │
2. 消息去重（message_id HashSet，最近 1000 条）
       │
3. 权限过滤
   ├── chat 白名单检查
   ├── user 白名单检查
   └── 不通过 → 拒绝回复（可选回复"无权限"）
       │
4. Session Queue（每 chat 独立队列，保证顺序）
   ├── 队列满 → client 超时 → 通知用户
   └── 队列中 → 串行出队处理
       │
5. Session 获取/创建
   ├── 查 mapping → 已有 session → 复用
   └── 无 session → 创建新 session → 写入 mapping
       │
6. 发送 "处理中..." 反馈（Thinking 卡片 / 文字）
       │
7. 构建消息 + 注入 ChannelSender 前缀
   └── "[张三/feishu] 你好，我想咨询..."
       │
8. 发送到 LLM（通过 Pipeline）
       │
9. 回复回写
   ├── 短消息 → 编辑 Thinking 卡片
   └── 长消息 → 分片（每片 ≤ 4000 字符）+ 新消息
```

**消息去重实现：**
```python
class ProcessedMessageTracker:
    """轻量消息去重器"""
    def __init__(self, max_size: int = 1000):
        self.seen: set[str] = set()
        self.max_size = max_size

    def is_duplicate(self, message_id: str) -> bool:
        if message_id in self.seen:
            return True
        self.seen.add(message_id)
        if len(self.seen) > self.max_size:
            # FIFO evict oldest 200
            self.seen = set(list(self.seen)[-800:])
        return False
```

参考实现：TeamClaw [lib.rs:68-94](.teamclaw-main/src-tauri/crates/teamclaw-gateway/src/lib.rs#L68-L94) — `ProcessedMessageTracker`。

#### 4.4.6 Channel Identity 模型

每条 IM 消息携带标识消息来源的 `ChannelSender` 元数据：

```python
@dataclass
class ChannelSender:
    platform: str       # "feishu", "wecom", "slack" 等
    external_id: str    # 平台侧用户 ID (open_id / user_id)
    display_name: str   # 用户展示名

    def to_prefix(self) -> str:
        """转为 LLM 可见的身份前缀"""
        return f"[{self.display_name}/{self.platform}]"
```

该前缀在消息进入 Pipeline 前注入，确保 Agent 知晓消息来源平台和用户身份。

参考实现：TeamClaw [lib.rs:51-56](.teamclaw-main/src-tauri/crates/teamclaw-gateway/src/lib.rs#L51-L56) — `ChannelSender` + send_message 前缀注入。

#### 4.4.7 消息分片与长消息处理

IM 平台对单条消息有长度限制（飞书 4000 字符，钉钉 5000 字符，Slack 40000 字符等），需要实现统一的消息分片器：

```python
def split_message(content: str, max_len: int = 4000) -> list[str]:
    """按行切割长消息，保证跨行不截断"""
```

参考实现：TeamClaw [feishu.rs:1864-1903](.teamclaw-main/src-tauri/crates/teamclaw-gateway/src/feishu.rs#L1864-L1903) — `split_message()`。

### 4.5 ACP 协议通信

#### 4.5.1 工作流编排协议

| 工作流节点 | ACP 实现 | 数据传递 |
|-----------|---------|---------|
| **Agent 节点（串行）** | `ACPSession.create() → send_message() → wait_response()` | 摘要传递 |
| **Agent 节点（并行）** | 多个并发 ACP Session → `asyncio.gather()` 收集 | 各自结果独立返回 |
| **条件分支** | 轻量 LLM 评估条件表达式 | 不创建 ACP Session |
| **人工审批** | `request_permission(allow_once/deny)` | 审批上下文 |
| **上下文传递** | `session.set_context(key, value)` | v1.0 摘要 / v1.1+ Session Forking |

#### 4.5.2 工作流执行序列

```mermaid
sequenceDiagram
  participant WF as 工作流引擎
  participant ACP as ACP Server
  participant AG1 as Agent A (客服)
  participant AG2 as Agent B (销售)
  participant AG3 as Agent C (数据分析)
  participant HUMAN as 人工审批

  WF->>ACP: 创建工作流 Session
  ACP->>AG1: 执行节点 1 (问题分析)
  AG1-->>ACP: 分析结果 + 摘要

  ACP->>ACP: 条件分支判断 (严重性)

  alt 需要销售
    ACP->>AG2: 串行 → Agent B
    AG2-->>ACP: 销售建议 + 摘要
  else 需要数据分析
    ACP->>AG3: 并行 → Agent C
    AG3-->>ACP: 数据结果 + 摘要
  end

  ACP->>HUMAN: request_permission (审批)
  HUMAN-->>ACP: allow_once
  ACP-->>WF: Session 完成
```

### 4.6 SSE 流式协议规范

#### 4.6.1 协议格式

```
POST /api/v1/agents/{id}/chat/stream
Content-Type: application/json

{
  "message": "用户输入",
  "conversation_id": "conv_xxx",       // 可选：新对话不传
  "knowledge_base_ids": ["kb_xxx"],    // 可选：覆盖默认绑定
  "stream": true,                       // 默认 true
  "last_event_id": "evt_42"            // 可选：断线重连，上一次收到的事件 ID
}
```

```
Response: text/event-stream

event: token
id: evt_1
data: {"type":"token","content":"你好"}

event: token
id: evt_2
data: {"type":"token","content":"，很高兴为您服务"}

event: tool_start
id: evt_3
data: {"type":"tool_start","tool":"search_knowledge","args":{"query":"产品规格"}}

event: tool_end
id: evt_4
data: {"type":"tool_end","tool":"search_knowledge","result":"找到3条相关结果"}

event: source_citation
id: evt_5
data: {"type":"citation","source":{"doc_name":"产品手册.pdf","paragraph":"第3段","score":0.92}}

event: confidence
id: evt_6
data: {"type":"confidence","score":0.87,"level":"high"}

event: done
id: evt_42
data: {"type":"done","usage":{"prompt_tokens":150,"completion_tokens":80,"total_tokens":230},"latency_ms":3200}

event: error
id: evt_43
data: {"type":"error","code":"MODEL_UNAVAILABLE","message":"LLM 模型不可用"}
```

所有 SSE 事件必须包含 `id` 字段（单调递增），用于客户端断线重连时通过 `last_event_id` 请求参数恢复。

#### 4.6.2 前端消费模式（v2: 带 SSESessionParser + AbortController）

```typescript
// SSE 解析器类 — 正确处理 chunk 边界截断
class SSESessionParser {
  private buffer: string = '';
  private onEvent: (eventType: string, data: any, eventId?: string) => void;
  private lastEventId: string | null = null;
  private abortController: AbortController;

  constructor(
    onEvent: (eventType: string, data: any, eventId?: string) => void,
    abortController: AbortController
  ) {
    this.onEvent = onEvent;
    this.abortController = abortController;
  }

  feed(chunk: string): void {
    this.buffer += chunk;
    const parts = this.buffer.split('\n\n');
    this.buffer = parts.pop() || '';  // 保留下一个完整事件可能跨 chunk 的部分

    for (const part of parts) {
      const trimmed = part.trim();
      if (!trimmed) continue;

      let eventType = 'message', eventData = '', eventId: string | null = null;
      for (const line of trimmed.split('\n')) {
        if (line.startsWith('event: ')) eventType = line.slice(7).trim();
        else if (line.startsWith('data: ')) eventData = line.slice(6).trim();
        else if (line.startsWith('id: ')) { eventId = line.slice(4).trim(); this.lastEventId = eventId; }
      }
      if (eventData) {
        this.onEvent(eventType, JSON.parse(eventData), eventId || undefined);
      }
    }
  }

  getLastEventId(): string | null { return this.lastEventId; }
  cancel(): void { this.abortController.abort(); }
}

// 前端 SSE 消费 — 带节流渲染（200ms） + AbortController 取消
// 每次收到新 Token 不立即渲染，等 200ms 或每 50 Token 批量渲染
// 避免 react-markdown 每次 Token 都全文重解析
const sendMessage = async (message: string) => {
  const controller = new AbortController();
  abortRef.current = controller;

  const response = await ky.post(url, { json: { message, conversation_id }, signal: controller.signal, timeout: false });
  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  const parser = new SSESessionParser((type, data, id) => {
    if (type === 'token') {
      accumulated += data.content;
      tokenCount++;
      throttledRender();  // 200ms 节流
    }
  }, controller);

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    parser.feed(decoder.decode(value));
  }
};

// useEffect 清理：组件卸载时取消 fetch
useEffect(() => {
  return () => abortRef.current?.abort();
}, []);
```

#### 4.6.3 SSE 事件类型

| 事件类型 | 触发 Stage | 用途 | 可缓存 |
|---------|-----------|------|--------|
| `token` | AgentExecute | 逐 Token 流式渲染 | 否 |
| `tool_start` | AgentExecute | 工具调用开始通知 | 否 |
| `tool_end` | AgentExecute | 工具调用结果通知 | 否 |
| `source_citation` | CitationInject | 引用来源标注 | 是 |
| `confidence` | ConfidenceRouter | 置信度分数更新 | 是 |
| `done` | Respond | 响应结束 + 用量统计 | 是 |
| `error` | 任意 Stage | 错误信息 | 是 |

---

## 5. 数据架构

### 5.1 实体关系图

```mermaid
erDiagram
    Agent ||--o{ Conversation : has
    Agent ||--o| ModelProfile : references
    Agent ||--o| ToolsetProfile : references
    Agent ||--o{ ChannelBinding : routes_to
    Agent ||--o{ KnowledgeBinding : binds

    Knowledge ||--o{ KnowledgeBinding : referenced_by
    Knowledge ||--o{ Document : contains
    Document ||--o{ Chunk : splitted_into

    Workflow ||--o{ WorkflowNode : contains
    WorkflowNode ||--o| Agent : uses
    Workflow ||--o{ WorkflowExecution : generates
    WorkflowExecution ||--o{ NodeExecution : contains
    WorkflowExecution ||--o{ WorkflowExecutionContext : tracks
    WorkflowExecutionContext ||--o| WorkflowNode : current_node
    NodeExecution ||--o{ AgentExecutionLog : logs

    Conversation ||--o{ Message : contains
    Message }o--|| Agent : from

    AuditLog ||--o| Agent : source
```

### 5.2 核心表详述

#### agents

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键，自动生成 |
| `name` | VARCHAR(50) | NOT NULL | Agent 名称 |
| `role_description` | TEXT | NOT NULL | 角色描述（自然语言）→ Hermes 系统提示 identity 层 |
| `system_prompt` | TEXT | NULLABLE | 用户自定义行为规则→ Hermes volatile 层 |
| `status` | VARCHAR(20) | DEFAULT 'draft' | `draft` / `published` / `paused` / `error` |
| `runner_type` | VARCHAR(20) | DEFAULT 'hermes' | `hermes` / `dify` / `coze` |
| `model_profile_id` | UUID | FK → model_profiles.id | 引用的模型配置 |
| `toolset_profile_id` | UUID | FK → toolset_profiles.id | 引用的工具集配置 |
| `knowledge_base_ids` | JSON | DEFAULT '[]' | 绑定的知识库 ID 列表 |
| `hermes_config` | JSON | NULLABLE | L3 Hermes 运行时参数覆盖 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |
| `updated_at` | TIMESTAMP | NOT NULL | UTC |

**索引**：`idx_agents_status` (status), `idx_agents_runner_type` (runner_type)

#### model_profiles

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `name` | VARCHAR(100) | NOT NULL | 用户友好名称（如"快速模型""精准模型"） |
| `provider` | VARCHAR(50) | NOT NULL | `ollama` / `openai` / `anthropic` / `openai_compatible` |
| `model` | VARCHAR(100) | NOT NULL | 模型名（`qwen2.5:7b` / `gpt-4o-mini`） |
| `base_url` | VARCHAR(500) | NOT NULL | API 基础地址 |
| `api_key` | TEXT | NULLABLE | 加密存储（`cryptography.fernet` 对称加密） |
| `parameters` | JSON | DEFAULT '{}' | `temperature`, `max_tokens`, `top_p` 等 |
| `is_default` | BOOLEAN | DEFAULT false | 是否为默认模型配置 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |
| `updated_at` | TIMESTAMP | NOT NULL | UTC |

#### toolset_profiles

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `name` | VARCHAR(100) | NOT NULL | 工具集名称 |
| `enabled_toolsets` | JSON | DEFAULT '[]' | 启用的 Hermes 工具集列表 |
| `disabled_toolsets` | JSON | DEFAULT '[]' | 禁用的工具集列表 |
| `guardrails_config` | JSON | DEFAULT '{}' | 护栏配置（输入/输出过滤级别） |
| `created_at` | TIMESTAMP | NOT NULL | UTC |
| `updated_at` | TIMESTAMP | NOT NULL | UTC |

#### channel_bindings

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `agent_id` | UUID | FK → agents.id | 绑定的 Agent |
| `platform` | VARCHAR(20) | NOT NULL | `web` / `feishu` / `dingtalk` / `slack` / `telegram` / `wecom` |
| `platform_channel_id` | VARCHAR(200) | NOT NULL | 平台通道标识 |
| `routing_strategy` | VARCHAR(20) | DEFAULT 'fixed' | `fixed` / `intent` / `mention` |
| `config` | JSON | DEFAULT '{}' | 平台特定配置 |
| `is_active` | BOOLEAN | DEFAULT true | 是否启用 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |

**唯一约束**：`(platform, platform_channel_id)` 唯一

#### knowledge_bases

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `name` | VARCHAR(100) | NOT NULL | 知识库名称 |
| `description` | TEXT | NULLABLE | 描述 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |
| `updated_at` | TIMESTAMP | NOT NULL | UTC |

#### documents

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `knowledge_base_id` | UUID | FK → knowledge_bases.id | 所属知识库 |
| `filename` | VARCHAR(255) | NOT NULL | 原始文件名 |
| `file_type` | VARCHAR(10) | NOT NULL | `pdf` / `docx` / `txt` / `md` / `csv` |
| `file_size` | INTEGER | NOT NULL | 文件大小（bytes） |
| `file_path` | VARCHAR(500) | NOT NULL | 存储路径 |
| `status` | VARCHAR(20) | DEFAULT 'pending' | `pending` / `indexing` / `ready` / `error` |
| `chunk_count` | INTEGER | DEFAULT 0 | 切片数 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |
| `updated_at` | TIMESTAMP | NOT NULL | UTC |

#### conversations

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `agent_id` | UUID | FK → agents.id | 关联 Agent |
| `title` | VARCHAR(200) | NULLABLE | 会话标题（自动生成） |
| `message_count` | INTEGER | DEFAULT 0 | 消息数 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |
| `updated_at` | TIMESTAMP | NOT NULL | UTC |

#### messages

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `conversation_id` | UUID | FK → conversations.id | 所属会话 |
| `role` | VARCHAR(10) | NOT NULL | `user` / `agent` / `system` |
| `content` | TEXT | NOT NULL | 消息内容 |
| `sources` | JSON | NULLABLE | 引用来源列表 |
| `feedback` | VARCHAR(10) | NULLABLE | `like` / `dislike` / NULL |
| `token_usage` | JSON | NULLABLE | `{"input": N, "output": N}` |
| `latency_ms` | INTEGER | NULLABLE | 响应耗时 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |

**索引**：`idx_messages_conversation` (conversation_id, created_at)

#### audit_logs

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `type` | VARCHAR(30) | NOT NULL | `agent_call` / `workflow_execution` / `system_operation` / `gateway_event` |
| `actor` | VARCHAR(100) | NOT NULL | 操作主体（agent_id / user_id / system） |
| `action` | VARCHAR(50) | NOT NULL | 操作类型（chat / create / update / delete / execute） |
| `input_data` | TEXT | NULLABLE | 输入内容 |
| `output_data` | TEXT | NULLABLE | 输出内容 |
| `metadata` | JSON | NULLABLE | 扩展信息（token_usage / duration_ms / model_name / confidence / platform） |
| `created_at` | TIMESTAMP | NOT NULL | UTC |

**索引**：`idx_audit_logs_created` (created_at), `idx_audit_logs_type` (type), `idx_audit_logs_actor` (actor)
**保留策略**：365 天后自动归档

#### workflows

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `name` | VARCHAR(100) | NOT NULL | 工作流名称 |
| `description` | TEXT | NULLABLE | 描述 |
| `status` | VARCHAR(20) | DEFAULT 'draft' | `draft` / `published` / `paused` |
| `layout_data` | JSON | NULLABLE | 画布布局数据 |
| `created_at` | TIMESTAMP | NOT NULL | UTC |
| `updated_at` | TIMESTAMP | NOT NULL | UTC |

#### workflow_nodes

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | UUID | PK | 主键 |
| `workflow_id` | UUID | FK → workflows.id | 所属工作流 |
| `type` | VARCHAR(20) | NOT NULL | `agent` / `condition` / `parallel` / `approval` / `start` / `end` |
| `label` | VARCHAR(100) | NULLABLE | 节点显示名称 |
| `config` | JSON | NOT NULL | 节点配置（Agent ID / 条件表达式 / 审批人） |
| `position_x` | REAL | NOT NULL | 画布 X 坐标 |
| `position_y` | REAL | NOT NULL | 画布 Y 坐标 |

### 5.3 三库分离原则

```
SQLite (backend/src/models/):
├── agents, model_profiles, toolset_profiles    → Agent 配置
├── channel_bindings                             → 通道路由
├── knowledge_bases, documents                   → 知识库元数据
├── workflows, workflow_nodes                    → 工作流定义
├── workflow_executions, node_executions         → 执行历史
├── workflow_execution_context                   → 跨 Agent 数据传递
├── conversations, messages                      → 对话数据
└── audit_logs                                    → 审计日志

Chroma (chromadb.PersistentClient, 持久化到 /app/data/chroma/):
├── 文档切片的向量索引
├── chunk_id ↔ Document ID 映射
└── 相似度检索结果 + metadata

Hermes State DB (~/.hermes/):
├── Agent 会话状态持久化
├── 记忆快照
└── 技能缓存
```

### 5.4 数据保留与清理策略

| 数据表 | 保留期 | 清理策略 | 执行方式 |
|--------|--------|---------|---------|
| `messages` | 90 天 | DELETE 过期消息 | 每日后台任务 |
| `conversations` | 90 天 | DELETE 关联会话（联动清理） | 每日后台任务 |
| `audit_logs` | 365 天 | 归档到文件 + DELETE 已归档记录 | 每日后台任务 |
| `workflow_executions` | 180 天 | DELETE 过期历史 | 每周后台任务 |
| `agent_execution_logs` | 180 天 | DELETE 过期日志 | 每周后台任务 |

---

## 6. API 设计规范

### 6.1 RESTful 版本化

所有 API 遵循 RESTful 规范，版本化路径：`/api/v1/...`

### 6.2 统一错误响应

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "detail": "Detailed technical information (optional)"
  }
}
```

### 6.3 标准错误码

| 错误码 | HTTP | 说明 |
|--------|------|------|
| `AUTH_INVALID_TOKEN` | 401 | Token 缺失或无效 |
| `AGENT_NOT_FOUND` | 404 | Agent ID 不存在 |
| `KNOWLEDGE_NOT_FOUND` | 404 | 知识库 ID 不存在 |
| `MODEL_UNAVAILABLE` | 503 | LLM 模型不可达或超时 |
| `VALIDATION_ERROR` | 400 | 请求参数校验失败 |
| `RATE_LIMITED` | 429 | 请求频率超限 |
| `SAFETY_BLOCKED` | 403 | Prompt 注入/敏感输出拦截 |
| `WORKFLOW_TIMEOUT` | 504 | 工作流执行超时 |
| `AGENT_BUSY` | 503 | Agent 池满 |
| `CONFIDENCE_TOO_LOW` | 200 | 置信度 < 0.4（非错误，业务路由） |

### 6.4 接口清单

| 方法 | 路径 | 说明 | Sprint |
|------|------|------|--------|
| `GET` | `/api/v1/agents` | Agent 列表 | 1 |
| `POST` | `/api/v1/agents` | 创建 Agent | 1 |
| `GET` | `/api/v1/agents/{id}` | Agent 详情 | 1 |
| `PUT` | `/api/v1/agents/{id}` | 更新 Agent | 1 |
| `DELETE` | `/api/v1/agents/{id}` | 删除 Agent | 1 |
| `POST` | `/api/v1/agents/{id}/chat/stream` | SSE 流式对话 | 1 |
| `GET` | `/api/v1/agents/{id}/conversations` | 会话历史 | 1 |
| `GET` | `/api/v1/settings/model-profiles` | 模型配置列表 | 1 |
| `POST` | `/api/v1/settings/model-profiles` | 创建模型配置 | 1 |
| `PUT` | `/api/v1/settings/model-profiles/{id}` | 更新模型配置 | 1 |
| `DELETE` | `/api/v1/settings/model-profiles/{id}` | 删除模型配置 | 1 |
| `POST` | `/api/v1/settings/model-profiles/{id}/test` | 测试模型连接 | 1 |
| `GET` | `/api/v1/settings/toolset-profiles` | 工具集配置列表 | 1 |
| `POST` | `/api/v1/settings/toolset-profiles` | 创建工具集配置 | 1 |
| `PUT` | `/api/v1/settings/toolset-profiles/{id}` | 更新工具集配置 | 1 |
| `DELETE` | `/api/v1/settings/toolset-profiles/{id}` | 删除工具集配置 | 1 |
| `GET` | `/api/v1/knowledge-bases` | 知识库列表 | 1 |
| `POST` | `/api/v1/knowledge-bases` | 创建知识库 | 1 |
| `DELETE` | `/api/v1/knowledge-bases/{id}` | 删除知识库 | 1 |
| `POST` | `/api/v1/knowledge-bases/{id}/documents` | 上传文档 | 1 |
| `GET` | `/api/v1/knowledge-bases/{id}/documents` | 文档列表 | 1 |
| `DELETE` | `/api/v1/knowledge-bases/{id}/documents/{doc}` | 删除文档 | 1 |
| `POST` | `/api/v1/knowledge-bases/{id}/query` | 检索测试 | 1 |
| `GET` | `/api/v1/audit/logs` | 审计日志 | 1 |
| `GET` | `/api/v1/health` | 健康检查 | 1 |
| `POST` | `/api/v1/settings/reset-token` | 重置 Token | 1 |
| `GET` | `/metrics` | Prometheus 指标 | 1 |
| `GET` | `/api/v1/workflows` | 工作流列表 | 2 |
| `POST` | `/api/v1/workflows` | 创建工作流 | 2 |
| `POST` | `/api/v1/workflows/{id}/execute` | 执行工作流 | 2 |
| `GET` | `/api/v1/channel-bindings` | 通道绑定列表 | 2 |
| `POST` | `/api/v1/channel-bindings` | 创建通道绑定 | 2 |
| `DELETE` | `/api/v1/channel-bindings/{id}` | 删除通道绑定 | 2 |

### 6.5 分页规范

所有列表接口统一使用：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `page` | int | 1 | 页码（从 1 开始） |
| `page_size` | int | 20 | 每页条数（最大 100） |

响应包含：

```json
{
  "data": [...],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

---

## 7. 安全架构

### 7.1 纵深防御模型

```mermaid
flowchart LR
    subgraph INBOUND["入站安全层"]
        CORS[CORS 中间件\n仅允许前端域名]
        AUTH[Auth 中间件\nBearer Token 验证]
        RATE[RateLimit Stage\nPipeline Stage 1]
        INPUT[InputFilter Stage\nPipeline Stage 2]
    end

    subgraph RUNTIME["运行时安全层"]
        ENCRYPT[API Key 加密\ncryptography.fernet]
        SAFE[安全存储\nDocker 挂载卷]
        SANDBOX[文件上传校验\n类型 + 大小 ≤ 20MB]
    end

    subgraph OUTBOUND["出站安全层"]
        OUTPUT[OutputFilter Stage\nPipeline Stage 6\nPII 脱敏]
        AUDIT[AuditLog Stage\nPipeline Stage 8]
        TRACE[可追溯性\n模型版本 + Prompt 版本]
    end

    Client[用户请求] --> CORS
    CORS --> AUTH
    AUTH --> RATE
    RATE --> INPUT
    INPUT --> RUNTIME
    RUNTIME --> OUTPUT
    OUTPUT --> AUDIT
    AUDIT --> TRACE
    TRACE --> Response[用户响应]
```

### 7.2 各层安全措施

| 层 | 措施 | 实现 |
|----|------|------|
| **传输安全** | HTTPS + CORS | FastAPI CORS 中间件，仅允许前端域名 |
| **认证** | Bearer Token | `Depends(verify_token)` 注入所有受保护路由，32 位随机 hex |
| **限流** | RateLimit Stage | 基于 IP/Agent ID，默认 60 req/min |
| **输入过滤** | InputFilter Stage | 规则 + LLM 双重 Prompt 注入检测，覆盖 10-15 种攻击模式 |
| **API Key 加密** | Fernet 对称加密 | `cryptography.fernet`，密钥从 `PLATFORM_ENCRYPTION_KEY` 环境变量读取 |
| **文件上传** | 类型+大小校验 | 仅允许 PDF/DOCX/TXT/MD/CSV，最大 20MB |
| **输出过滤** | OutputFilter Stage | 手机号/身份证/银行卡/API Key 脱敏 |
| **审计日志** | AuditLog Stage | 记录所有 AI 调用的输入/输出/Token/耗时/模型版本 |
| **可追溯性** | 版本标记 | Agent 回复携带模型版本 hash 和 Prompt 版本号 |
| **数据保留** | 自动清理 | 对话 90 天，审计日志 365 天 |

### 7.3 AI 安全约束

| 约束 | 说明 |
|------|------|
| Prompt 注入检测 | 必须在 Pipeline Stage 2 中执行，不遗漏任何入口 |
| 输出过滤 | 必须在 Agent 响应后、发送给用户前执行（Pipeline Stage 6） |
| RAG 检索内容 | 必须经过安全过滤后再注入 Agent 上下文 |
| 红队测试用例 | 每季度补充不少于 10 种新攻击模式 |
| OWASP LLM Top 10 | 测试覆盖为安全验收的强制门禁 |
| Agent 对话显示 | 必须显示"您正在与 AI 数字专员对话"提醒 |

---

## 8. 部署架构

### 8.1 Docker Compose 部署

```yaml
version: '3.8'
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data              # SQLite + Chroma + 文件存储
      - ./config:/app/config          # 配置文件
      - hermes_home:/root/.hermes     # Hermes State DB
    environment:
      - DATABASE_URL=sqlite+aiosqlite:///app/data/platform.db
      - CHROMA_PATH=/app/data/chroma
      - FILE_STORAGE_PATH=/app/data/files
      - HERMES_HOME=/root/.hermes
      - PLATFORM_ENCRYPTION_KEY=${PLATFORM_ENCRYPTION_KEY}
      - API_AUTH_TOKEN=${API_AUTH_TOKEN}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      backend:
        condition: service_healthy
    restart: unless-stopped

  # Ollama 可选服务
  ollama:
    image: ollama/ollama:latest
    profiles: ["with-ollama"]
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    restart: unless-stopped

volumes:
  hermes_home:
  ollama_data:
```

### 8.2 部署架构图

```mermaid
flowchart TB
    subgraph DOCKER["Docker Host (单机)"]
        NET["docker-network"]

        subgraph FE["frontend 容器"]
            NGINX["Nginx\n端口 80\n静态文件 + API 代理"]
        end

        subgraph BE["backend 容器"]
            FASTAPI["uvicorn\nFastAPI Server\n端口 8000"]
            GW["Hermes Gateway\n(内嵌)"]
        end

        subgraph VOL["Docker 挂载卷"]
            V_DATA["./data/\nSQLite + 文件"]
            V_CHROMA["./data/chroma/\nChroma 持久化"]
            V_CONFIG["./config/\n配置文件"]
            V_HERMES["hermes_home\nHermes State"]
        end

        subgraph OPT["可选容器 (with-ollama profile)"]
            OLLAMA["ollama:latest\n端口 11434"]
            V_OLLAMA["ollama_data\n模型存储"]
        end
    end

    Browser["用户浏览器"] -->|":3000"| NGINX
    Feishu["飞书"] -->|"Webhook"| NGINX
    Dingtalk["钉钉"] -->|"Webhook"| NGINX

    NGINX -->|"/api/*"| FASTAPI
    NGINX -->|"/*"| NGINX_STATIC["Nginx 静态文件"]

    FASTAPI --> V_DATA
    FASTAPI --> V_CHROMA
    FASTAPI --> V_CONFIG
    FASTAPI --> V_HERMES

    FASTAPI -.->|"LLM 推理"| OLLAMA
    FASTAPI -.->|"LLM 推理"| OAI["外部 OpenAI 兼容 API\n(互联网)"]
```

### 8.3 环境变量清单

| 变量 | 说明 | 必填 | 默认值 |
|------|------|------|--------|
| `DATABASE_URL` | SQLite 数据库路径 | 否 | `sqlite+aiosqlite:///app/data/platform.db` |
| `CHROMA_PATH` | Chroma 持久化路径 | 否 | `/app/data/chroma` |
| `FILE_STORAGE_PATH` | 文件存储路径 | 否 | `/app/data/files` |
| `HERMES_HOME` | Hermes State DB 路径 | 否 | `/root/.hermes` |
| `PLATFORM_ENCRYPTION_KEY` | API Key 加密密钥（32 位 Fernet 密钥） | **是** | 自动生成 |
| `API_AUTH_TOKEN` | Bearer Token（32 位随机 hex） | **是** | 自动生成 |
| `FEISHU_APP_ID` | 飞书 App ID | 否 | — |
| `FEISHU_APP_SECRET` | 飞书 App Secret | 否 | — |
| `SLACK_BOT_TOKEN` | Slack Bot Token | 否 | — |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot Token | 否 | — |

---

## 9. 可观测性与 AI 评估

### 9.1 双轨评估体系

```mermaid
flowchart TB
    subgraph OFFLINE["离线评估体系"]
        TS[测试用例集\n100条 RAG + 20条 角色]
        EVAL[评估脚本\n召回率/准确率/幻觉率]
        REPORT[评估报告\n结构化 JSON]
    end

    subgraph ONLINE["在线监控体系"]
        METRICS[Prometheus 指标]
        ALERT[告警规则]
        GRAFANA[Grafana 看板]
    end

    subgraph PL_METRICS["Pipeline 埋点"]
        PL[Pipeline Stage 埋点]
        LOG[审计日志]
        FB[用户反馈\n赞/踩]
    end

    subgraph DRIFT["漂移检测"]
        WEEKLY[每周测试集评估]
        COMPARE[对比基线\nKL 散度/PSI]
        ROLLBACK[自动回退\n配置版本]
    end

    PL_METRICS --> METRICS
    PL_METRICS --> LOG
    PL_METRICS --> FB
    METRICS --> ALERT
    METRICS --> GRAFANA

    TS --> EVAL
    EVAL --> REPORT

    WEEKLY --> COMPARE
    COMPARE -->|KL>0.1 / PSI>0.1| ROLLBACK
    REPORT -.->|"基线对比"| COMPARE
```

### 9.2 Pipeline 埋点指标

| Pipeline Stage | 指标名 | 类型 | 标签 | 告警阈值 |
|---------------|--------|------|------|---------|
| RateLimitStage | `rate_limit_blocked_total` | Counter | agent_id | > 100/s 持续 5min |
| InputFilterStage | `input_filter_blocked_total` | Counter | agent_id | — |
| RAGRetrievalStage | `rag_retrieval_latency_seconds` | Histogram | agent_id, kb_id | p95 > 3s |
| AgentExecuteStage | `agent_call_latency_seconds` | Histogram | agent_id | p99 > 10s |
| AgentExecuteStage | `agent_call_failures_total` | Counter | agent_id, error_code | > 5% 持续 5min |
| AgentExecuteStage | `agent_token_usage_total` | Counter | agent_id, model | — |
| OutputFilterStage | `output_filter_redacted_total` | Counter | agent_id | — |
| AuditLogStage | `user_satisfaction_score` | Gauge | agent_id | < 60% 持续 1h |
| 全局 | `agent_pool_active_instances` | Gauge | — | — |
| 全局 | `transfer_to_human_ratio` | Gauge | agent_id | > 30% |

### 9.3 Prometheus 端点

```python
# backend/src/monitoring.py
from prometheus_client import Counter, Histogram, Gauge, generate_latest

rag_latency = Histogram(
    'rag_retrieval_latency_seconds',
    'RAG retrieval latency',
    ['agent_id', 'kb_id'],
    buckets=[0.1, 0.25, 0.5, 1.0, 2.0, 5.0]
)

agent_call_counter = Counter(
    'agent_calls_total',
    'Total agent calls',
    ['agent_id', 'status', 'model']
)

agent_pool_gauge = Gauge(
    'agent_pool_active_instances',
    'Currently active agent instances in pool'
)

# FastAPI /metrics 端点
@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type="text/plain")
```

### 9.4 评估工具集成

| 评估类型 | 工具 | 部署方式 | Sprint |
|---------|------|---------|--------|
| Prompt 管理 + 离线评估 | Langfuse | 自托管 Docker | 3 |
| 生产监控 + Embedding 漂移检测 | Arize Phoenix | 自托管 Docker | 3 |
| 评估数据集管理 | 自研（内置模块） | 内嵌平台 | 2 |
| 指标采集 + 告警 | Prometheus + Grafana | Docker Compose 可选 | 1（预留端点） |
| 模型漂移检测 | 自研脚本（KL/PSI 计算） | 内嵌平台 | 3 |

### 9.5 置信度路由系统

| 置信度 | Pipeline 行为 | 前端表现 | 滞后区间 |
|--------|-------------|---------|---------|
| ≥ 0.8 | 正常回复 | 正常气泡 + 引用来源 | — |
| 0.6 ~ 0.8 | 回复 + 灰色提示 | "以上信息仅供参考，建议核实关键数据" | — |
| 0.4 ~ 0.6 | 回复 + 黄色提示 + 转人工按钮 | "把握度有限，建议咨询专家" + 转人工按钮 | 高→低在 0.55 切 |
| < 0.4 | 不回复，主动转人工 | 转接过渡卡片 → 排队状态 | 低→高在 0.65 切 |

**Pipeline 集成**：ConfidenceRouterStage 作为独立 Stage（5b），在 AgentExecuteStage 之后、OutputFilterStage 之前执行。

---

## 10. 架构决策记录 (ADR)

### ADR-001: Hermes Agent 作为 Python 库内嵌而非独立进程

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | 平台需要管理大量 Agent 实例，每个数字专员对应一个 AIAgent。独立进程方案会引入进程间通信开销和运维复杂度 |
| **决策** | Hermes AIAgent 通过 `from hermes import AIAgent` 直接内嵌在 Python 进程中 |
| **理由** | 消除进程间序列化开销，共享内存 Agent 池管理更高效，Docker 部署时单容器承载全部 Agent |
| **后果** | 所有 Agent 共享 Python GIL，单进程内存受限（预估 128 Agent × ~50MB ≈ 6.4GB），无法独立扩缩容 |

### ADR-002: EventBus + Pipeline 取代直接调用 Agent

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | AstrBot 参考显示，直接调用 Agent 会导致安全过滤遗漏、审计不完整、扩展困难 |
| **决策** | 所有消息统一通过 EventBus (asyncio.Queue) 进入，经过 9 阶段 Pipeline 处理后到达 Agent |
| **理由** | 单一入口确保安全过滤不遗漏，审计日志自动覆盖所有消息，Stage 可插拔方便扩展 |
| **后果** | 消息处理增加 9 阶段 overhead（预估 ~50-200ms），Stage 需显式管理 Event 上下文 |

### ADR-003: Chroma + BM25 + RRF 混合检索

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | 纯向量检索在关键词精确匹配场景下表现不佳（产品型号、合同编号等） |
| **决策** | 双路召回 + RRF 融合，BM25 优先使用 SQLite FTS5，回退使用 `rank_bm25` 库 |
| **理由** | RRF 实现仅约 50 行代码，SQLite FTS5 零依赖，AstrBot 已验证中文场景有效性 |
| **后果** | 双路检索增加约 200-500ms 延迟，FTS5 索引需与文档切片同步更新 |

### ADR-004: v1.0 使用静态 Bearer Token 鉴权

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | 平台 v1.0 为单用户私有化部署，无需多用户权限管理，但 API 仍需防未授权访问 |
| **决策** | 32 位随机 hex Token 作为静态 Bearer Token，通过 FastAPI `Depends()` 注入 |
| **理由** | 单用户场景 JWT/OAuth2 增加不必要复杂度，32 位随机 hex 提供 128 位熵足够 |
| **后果** | Token 泄露需手动重置（提供重置 API），无法按用户粒度授权，前端需注入 Token |

### ADR-005: 置信度路由作为独立 Pipeline Stage

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | PRD 定义了三级置信度阈值，需要在 Pipeline 中决定何时转人工、何时回复、何时附加提示 |
| **决策** | 置信度路由实现为 Pipeline 的独立 Stage（ConfidenceRouterStage），在 AgentExecuteStage 之后、RespondStage 之前执行 |
| **理由** | Stage 化设计保持 Pipeline 一致性，滞后区间逻辑需要维护会话级状态，转人工决策与 Agent 执行解耦 |
| **后果** | 需要维护会话级状态存储，增加一个 Pipeline Stage，延迟增加约 10-20ms |

### ADR-006: SQLite 起步 + 预留 PostgreSQL 迁移路径

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | 目标用户是中小企业，Docker Compose 单机部署是核心场景，需最低运维复杂度 |
| **决策** | v1.0 使用 SQLite + SQLAlchemy 2.0 async，代码层通过 SQLAlchemy 抽象方言差异，预留 PostgreSQL 迁移接口 |
| **理由** | SQLite 零配置、嵌入式、与 Docker 部署哲学一致；SQLAlchemy 2.0 async 支持多方言，迁移只需改 connection URL |
| **后果** | SQLite 并发写入有限（WAL 模式缓解），不支持分布式；高并发场景需迁移 PostgreSQL |

### ADR-007: Vendored Hermes — 仓库内嵌源码 + 启动契约校验

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | Hermes AIAgent 是平台的核心 Agent 执行引擎，其 `__init__` 有 ~50 个参数且 API 可能随版本变化。如果从 PyPI 安装，升级可能静默导致不兼容。平台核心对话功能不能降级运行 |
| **决策** | 将 Hermes 源码 vendor 到 `.hermes/` 目录，适配器从 vendored 源码导入（不走 pip）。导入时执行 API 签名契约校验。适配器基于平台 `AgentRunner` 抽象接口，通过 `asyncio.to_thread` + `asyncio.Queue` 将 Hermes 同步 API 桥接到平台异步 Pipeline |
| **理由** | 1) 源码在 repo 中版本管理，API 变更由团队控制 2) 契约校验确保启动时快速失败 3) Hermes 更新是显式的 git 操作，非静默 pip upgrade 4) 零外部依赖风险 |
| **后果** | `.hermes/` 目录增加 ~40MB 仓库体积；升级 Hermes 需要手动替换 vendor 目录 + 跑契约测试；Adapter 需同步跟进 Hermes API 变化 |

**实现位置**：`backend/src/ai/runner/hermes_adapter.py`
**契约校验**：模块导入时自动执行 `_validate_hermes_contract()`，不匹配则 RuntimeError
**同步→异步桥接**：`_StreamBridge` 类通过 `asyncio.Queue` + `call_soon_threadsafe` 连接 Hermes 同步 callback 和平台异步 generator

### ADR-008: AstrBot 设计模式参考的合规处理

| 属性 | 值 |
|------|-----|
| **状态** | Accepted |
| **上下文** | 平台参考了 AstrBot v4.25.1（AGPL-3.0）的设计模式（Pipeline Onion / EventBus / Hook 系统 / Provider 回退链 / 上下文预算管理）。需要对设计参考进行合规处理，确保平台代码不违反 AGPL-3.0 许可证 |
| **决策** | 1) 仅参考设计模式（概念层），不复制 AstrBot 源码；2) 所有采纳能力的接口/实现均与 AstrBot 有显著差异化；3) 在 `archive/astrbot-analysis.md` §13 保留采纳跟踪记录 |
| **理由** | 1) 设计模式/思想不受版权保护 2) 接口+实现均已重新设计，无逐行/逐段复制 3) 跟踪记录确保透明可审计 |
| **后果** | 保持差异证明的持续更新；如果未来需要直接集成 AstrBot 组件，需要 AGPL-3.0 合规处理 |

**差异证明**（Platform vs AstrBot）：

| 维度 | AstrBot | 本平台 | 差异点 |
|------|---------|--------|--------|
| **Runner 接口** | `BaseAgentRunner` + `reset/step/done` | `AgentRunner` + `mount/execute_turn/run_to_completion` | 类名不同、方法签名不同、语义不同 |
| **状态机** | `AgentState: IDLE/SLEEPING/WAITING/ERROR` | `AgentStatus: IDLE/ACTIVE/COMPLETED/FAILED` | 状态不同、枚举类型不同 |
| **Hook 系统** | `BaseAgentRunHooks` (6 钩子, 同步) | `RunnerHooks` (6 钩子, 异步友好) | 数据结构不同、参数签名不同 |
| **Pipeline** | 递归 AsyncGenerator Onion 模型 | 3-Phase 线性调度模型 | 调度算法完全不同 |
| **事件类型** | 16 种事件类型（含平台特有事件） | 5 种 RunnerEvent + SSE 6 事件 | 事件分类不同、粒度不同 |
| **技术栈** | Vue 3 + FAISS + 自有 ORM | React 18 + Chroma + SQLAlchemy | 技术选型完全不同 |

**参考来源**：`archive/astrbot-analysis.md` §12 深度分析 + §13 采纳跟踪

---

## 11. 质量属性权衡

| 属性 | 方法 | 权衡 |
|------|------|------|
| **性能** | Agent 池 LRU 缓存 + 懒初始化 + 预预热 | 预热增加启动时间 ~2-3s/实例；128 实例上限限制并发 |
| **一致性** | SQLite + SQLAlchemy 2.0 ACID 事务 | 单机一致性强，但不支持分布式事务 |
| **可用性** | 单机 Docker Compose 部署 + 健康检查 + 自动重启 | 无内置高可用，Docker 重启恢复 |
| **安全** | Prompt 注入检测 + PII 过滤 + 加密 API Key | 双重检测增加延迟 ~100-200ms；审计日志增加存储开销 |
| **可扩展性** | 单进程 Agent 池（最大 128 实例） | 单机 5-10 并发用户；超出需多进程架构 |
| **可审计性** | 全程审计日志（Pipeline Stage 8） | 每次 Agent 调用产生一条审计记录，单次对话 ~1-2KB 存储 |
| **延迟** | RAG 检索双路召回 + SSE 流式响应 | 双路召回增加 ~200-500ms 检索延迟，但 SSE 首 Token 在 500ms 内到达 |
| **可维护性** | Pipeline 插拔式 Stage 设计 | 增加/修改 Stage 简单，但 Stage 间数据依赖需显式管理 Event 上下文 |
| **易用性** | 零代码 Agent 创建 + 可视化 DAG 画布 | 简化了用户操作但限制了灵活性；复杂场景需代码扩展 |
| **成本** | 本地 Ollama + 本地 Sentence-Transformers | 降低推理和 Embedding 的 API 成本，但需要 GPU 资源 |

---

## 12. 风险与缓解

| 风险 | 影响 | 可能性 | 缓解 |
|------|------|--------|------|
| **Hermes Agent 版本升级破坏兼容性** | Agent 行为异常，对话中断 | 中 | **已通过 ADR-007 解决**：源码 vendor 到 `.hermes/` + 启动契约校验 + 适配器隔离。Hermes 升级由 git diff 显式控制，非静默 pip upgrade |
| **单进程 Agent 池 128 实例不够** | 并发用户受限 | 中 | LRU + Idle TTL；v1.1 设计多进程/多节点扩展方案 |
| **Pipeline Stage 阻塞导致全链路超时** | 用户等待超时 | 中 | 每个 Stage 独立超时 + 熔断机制，超时 Stage 跳过并日志告警 |
| **RAG 检索质量不达预期** | Agent 回复质量下降，幻觉率上升 | 中 | Chroma + BM25 + RRF + 可选重排序；离线评估 Top-3 召回率 |
| **Prompt 注入绕过检测** | Agent 被诱导执行非预期行为 | 低 | 规则 + LLM 双重检测；红队测试用例持续补充 |
| **SQLite 并发写入冲突** | 高并发下写入失败 | 低 | WAL 模式 + asyncio 锁；监控写入延迟，超标时迁移 PostgreSQL |
| **多通道 Gateway 会话路由冲突** | 消息错发到错误 Agent | 低 | 三级路由策略 + 日志审计 + 唯一性约束 |
| **Agent 配置变更时对话中断** | 用户对话中断，上下文丢失 | 中 | 优雅驱逐：等待当前对话完成；强制驱逐时持久化状态到 State DB |
| **置信度阈值误判导致不必要转人工** | 用户被打断，人工成本上升 | 中 | 滞后区间 + 连续转人工跳过机制 |
| **Langfuse/Arize 评估工具部署复杂** | 评估体系落地延迟 | 低 | Sprint 1 只暴露 Prometheus 端点，评估工具作为 Sprint 3 独立增量 |
| **前端 SSE 断连** | 流式响应中断 | 中 | 前端自动重连 3 次 + 顶部警告条；SSE 消息包含 `id` 用于断线重连 |

---

## 附录 A：目录结构

```
multi-agent-platform/
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── src/
│       ├── __init__.py
│       ├── main.py                    # FastAPI 入口、CORS、异常处理器
│       ├── config.py                  # 应用配置（环境变量读取 + Token 管理）
│       ├── database.py                # SQLAlchemy async 引擎 + Session
│       ├── auth.py                    # verify_token 依赖注入
│       ├── monitoring.py              # Prometheus 指标定义
│       ├── models/                    # SQLAlchemy ORM 模型
│       │   ├── __init__.py
│       │   ├── agent.py
│       │   ├── model_profile.py
│       │   ├── toolset_profile.py
│       │   ├── channel_binding.py
│       │   ├── knowledge_base.py
│       │   ├── document.py
│       │   ├── audit_log.py
│       │   ├── workflow.py
│       │   ├── conversation.py
│       │   └── message.py
│       ├── schemas/                   # Pydantic v2 请求/响应模型
│       │   ├── __init__.py
│       │   ├── agent.py
│       │   ├── model_profile.py
│       │   ├── toolset_profile.py
│       │   ├── knowledge_base.py
│       │   └── chat.py
│       ├── api/
│       │   ├── __init__.py
│       │   ├── errors.py              # PlatformException + 全局 handler
│       │   ├── main.py                # 路由注册
│       │   └── v1/
│       │       ├── __init__.py
│       │       ├── agents.py
│       │       ├── model_profiles.py
│       │       ├── toolset_profiles.py
│       │       ├── knowledge_bases.py
│       │       ├── chat.py
│       │       └── audit.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── agent_service.py
│       │   ├── orchestrator.py        # HermesRuntimeOrchestrator
│       │   └── audit_service.py
│       ├── pipeline/
│       │   ├── __init__.py
│       │   ├── event_bus.py           # EventBus (asyncio.Queue)
│       │   ├── scheduler.py           # PipelineScheduler (3-Phase 线性)
│       │   ├── stage.py               # Stage 基类 + register_stage
│       │   └── stages/
│       │       ├── __init__.py
│       │       ├── rate_limit.py
│       │       ├── input_filter.py
│       │       ├── intent_router.py
│       │       ├── rag_retrieval.py
│       │       ├── agent_execute.py
│       │       ├── confidence_router.py
│       │       ├── output_filter.py
│       │       ├── citation_inject.py
│       │       ├── audit_log.py
│       │       └── respond.py
│       └── ai/
│           ├── __init__.py
│           ├── rag_engine.py          # Chroma + BM25 + RRF
│           ├── agent_pool.py          # AgentPool 管理
│           ├── document_processor.py  # 文档上传/分块/索引
│           └── runner/
│               ├── __init__.py
│               ├── base.py            # AgentRunner 抽象基类 + AgentStatus 状态机
│               └── hermes_adapter.py  # HermesAgentRunner 实现（vendor 导入 + 契约校验）
│
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── theme.ts                  # Ant Design 5 主题配置
│       ├── api/
│       │   └── client.ts             # ky 实例 + Token 注入 + 错误拦截
│       ├── stores/
│       │   ├── agentStore.ts
│       │   ├── chatStore.ts
│       │   ├── kbStore.ts
│       │   └── uiStore.ts
│       ├── pages/
│       │   ├── Dashboard.tsx
│       │   ├── AgentList.tsx
│       │   ├── AgentForm.tsx
│       │   ├── AgentChat.tsx
│       │   ├── KnowledgeBase.tsx
│       │   ├── KnowledgeBaseDetail.tsx
│       │   └── Settings.tsx
│       ├── components/
│       │   ├── Layout.tsx
│       │   ├── AuthGuard.tsx
│       │   ├── common/
│       │   │   └── ErrorBoundary.tsx
│       │   ├── CitationPanel.tsx
│       │   ├── SSEChat.tsx
│       │   ├── ConfidenceBanner.tsx
│       │   └── AgentStatus.tsx
│       └── schemas/
│           └── agent.ts              # Zod 校验 Schema
│
├── docker-compose.yml
├── .env.example
├── CLAUDE.md
└── spec-driven-dev/
    ├── CONSTITUTION.md
    ├── WORKFLOW.md
    ├── specs/
    ├── plans/
    └── tasks/
```

---

## 附录 B：依赖清单

### 后端依赖

| 包 | 用途 | 版本约束 |
|----|------|---------|
| `fastapi` | API 框架 | ≥0.115 |
| `uvicorn[standard]` | ASGI 服务器 | — |
| `sqlalchemy[asyncio]` | ORM | ≥2.0 |
| `aiosqlite` | SQLite async 驱动 | — |
| `pydantic` | 数据验证 | ≥2.0 |
| `sse-starlette` | SSE 流式响应 | — |
| `hermes-agent` | Agent 运行时 | 0.14.x |
| `chromadb` | 向量检索 | — |
| `rank-bm25` | 稀疏检索（回退） | — |
| `sentence-transformers` | 本地嵌入模型 | — |
| `cryptography` | API Key 加密 | — |
| `python-docx` | DOCX 文档解析 | — |
| `PyMuPDF` | PDF 文档解析 | — |
| `pandas` | CSV 解析 | — |
| `langchain-text-splitters` | 文本切片 | — |
| `prometheus-client` | 指标采集 | — |
| `watchfiles` | 文件监听/热重载 | — |

### 前端依赖

| 包 | 用途 |
|----|------|
| `react` | UI 框架 |
| `typescript` | 类型系统 |
| `antd` | UI 组件库 |
| `@ant-design/icons` | 图标库 |
| `react-router-dom` | 路由 |
| `zustand` | 客户端状态管理 |
| `@tanstack/react-query` | 服务端状态管理 |
| `ky` | HTTP 客户端（支持 ReadableStream） |
| `react-markdown` | Markdown 渲染 |
| `remark-gfm` | GFM 扩展 |
| `react-syntax-highlighter` | 代码块高亮 |
| `reactflow` | DAG 画布 |
| `chart.js` + `react-chartjs-2` | 图表 |
| `zod` | Schema 校验 |
| `vitest` + `@testing-library/react` | 测试 |

---

## 附录 C：Sprint 规划映射

| Sprint | 本架构文档覆盖范围 | 状态 |
|--------|-------------------|------|
| **Sprint 1 Foundation** | §4.1 Pipeline/EventBus, §4.2 Agent Runner + Agent Pool, §4.3 RAG Engine, §5 Data Architecture, §6 API, §7 Security, §8 Deployment, §9.2-9.3 Pipeline 埋点 | 已规划 |
| **Sprint 2 Multi-Channel + Workflow** | §4.4 Multi-Channel Gateway, §4.5 ACP Protocol, §4.6 SSE Protocol, §5 Workflow 表, §9.4 置信度路由 + Provider 回退链 + 上下文预算管理（ADR-008 AstrBot 能力采纳） | 规划中 |
| **Sprint 3 Evaluation & Compliance** | §9.1 双轨评估体系, §9.4 评估工具集成, 漂移检测 + 插件系统 | 规划中 |

---

> **文档维护**：本架构文档随 Sprint 进展持续更新。每次 Sprint 规划时需重新审视 ADR 是否需要更新，质量属性是否满足需求。
> **合规要求**：所有实现必须遵守 CONSTITUTION.md 的最高约束。架构变更需记录 ADR，经团队评审后方可执行。
