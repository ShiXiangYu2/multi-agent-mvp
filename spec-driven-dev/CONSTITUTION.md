# 项目宪法 / Project Constitution

> **不可违背原则**：本文件是项目的最高约束。所有 Spec、执行计划和代码都必须遵守本文件的每一条规则。
> 修改本文件需要团队集体决策，AI 不得擅自修改。

> 生成日期：2026-05-21
> 版本：v2.3
> 架构基线：PRD v2.1 + architecture-design.md（Hermes Agent 深度集成 + AstrBot-inspired 设计模式 + AI 评估与合规体系 + C4 架构模型）+ ui-ux-design.md（UI/UX 设计规范 v1.0）

---

## 1. API 设计

### 1.1 规范
- [x] 所有 API 遵循 RESTful 规范，版本化路径（`/api/v1/...`）
- [x] 所有 API 使用 Python FastAPI，异步（async/await）
- [x] 错误响应统一格式（参考 architecture-design.md）：
  ```json
  {"error": {"code": "ERROR_CODE", "message": "Human-readable message", "detail": "Detailed info (optional)"}}
  ```
- [x] Pydantic v2 用于请求/响应模型
- [ ] 所有 API 必须有 OpenAPI 文档（FastAPI 自动生成，需补充 descriptions）
- [ ] 分页接口统一使用 `?page=1&page_size=20` 参数
- [ ] SSE 流式接口统一使用 `text/event-stream` 格式

### 1.2 版本策略
- [x] 向后兼容的变更：小版本递增（当前 v0.0.0）
- [x] 破坏性变更：大版本递增，旧版本至少维护 3 个月

### 1.3 流式协议
- [x] SSE 是 Agent 聊天的标准流式协议
- [x] SSE event 类型：token | tool_start | tool_end | error | done | source_citation
- [ ] SSE 响应使用 `sse-starlette` 库实现
- [ ] SSE data 事件格式统一为 `data: {"type": "<event_type>", "content": "<payload>"}`
- [ ] 所有 SSE 消息必须包含 `id` 字段用于断线重连
- [ ] SSE 对话 API 使用 POST 方法（前端使用 `fetch + ReadableStream` 消费，而非 `EventSource`）

### 1.4 A/B 测试 API
- [ ] 实验组/控制组流量按企业 ID Hash 分割，确保同一企业体验一致
- [ ] 默认流量分配：90% 控制组 : 10% 实验组
- [ ] A/B 测试最小评估周期为 14 天
- [ ] A/B 测试结果需统计检验（p < 0.05）后方可决策

### 1.5 标准错误码
- [ ] `AUTH_INVALID_TOKEN` — 401 Token 缺失或无效
- [ ] `AGENT_NOT_FOUND` — 404 Agent ID 不存在
- [ ] `KNOWLEDGE_NOT_FOUND` — 404 知识库 ID 不存在
- [ ] `MODEL_UNAVAILABLE` — 503 LLM 模型不可达或超时
- [ ] `VALIDATION_ERROR` — 400 请求参数校验失败（Pydantic）
- [ ] `RATE_LIMITED` — 429 请求频率超限
- [ ] `SAFETY_BLOCKED` — 403 安全策略拦截（Prompt 注入/敏感输出）
- [ ] `WORKFLOW_TIMEOUT` — 504 工作流执行超时
- [ ] `AGENT_BUSY` — 503 Agent 池满，无法创建新实例
- [ ] `CONFIDENCE_TOO_LOW` — 200 Agent 置信度 < 0.4，触发转人工路由（非错误，业务路由）
- [ ] 所有错误码通过 `PlatformException` 统一抛出，在 `@app.exception_handler` 中捕获转换为统一格式
- [ ] `PlatformException(code, message, status_code, detail)` 实现参考 architecture-design.md

---

## 2. 安全

### 2.1 基础安全
- [x] CORS 已配置，仅允许前端域名访问
- [x] SQLite 数据库存储在 Docker 挂载卷中
- [x] v1.0 使用静态 Bearer Token 鉴权：系统首次启动自动生成 32 位随机 hex Token，通过 `Depends(verify_token)` 注入受保护路由
- [x] Token 重置 API：`POST /api/v1/settings/reset-token` — 旧 Token 立即失效
- [x] API Key 加密存储：`cryptography.fernet` 对称加密，密钥从 `PLATFORM_ENCRYPTION_KEY` 环境变量读取
- [ ] 用户输入必须经过 Prompt 注入检测（InputFilter + LLM 辅助双重检测）
- [ ] Agent 输出必须经过敏感信息过滤（OutputFilter：PII/手机号/身份证/API Key 脱敏）
- [ ] 敏感数据（API Key、数据库路径）禁止出现在日志中
- [ ] 文件上传必须校验类型和大小（最大 20MB，支持 PDF/DOCX/TXT/MD/CSV）
- [ ] 文档切片策略：固定大小 512 tokens，overlap 64 tokens
- [ ] 安全防护三层架构：入站（CORS→Auth→RateLimit）→ 运行时（API Key 加密）→ 出站（OutputFilter→AuditLog）

### 2.2 AI 安全
- [ ] Prompt 注入检测必须在 Pipeline Stage 中执行，不遗漏任何入口
- [ ] 输出过滤必须在 Agent 响应后、发送给用户前执行
- [ ] RAG 检索内容必须经过安全过滤后再注入 Agent 上下文
- [ ] 红队测试用例库持续维护，每季度补充不少于 10 种新攻击模式
- [ ] OWASP LLM Top 10 测试覆盖为安全验收的强制门禁

### 2.3 隐私与合规
- [ ] 对话历史默认保留 90 天，到期自动清理
- [ ] 审计日志默认保留 365 天，到期归档
- [ ] 账号注销 30 天内可恢复，超期永久删除所有个人数据
- [ ] Agent 对话界面必须显示"您正在与 AI 数字专员对话"提醒
- [ ] 所有 Agent 回复可追溯至模型版本和 Prompt 版本

---

## 3. 架构原则

### 3.1 Hermes 运行时
- [ ] 每个数字专员 = 一个 Hermes AIAgent 实例（或池化管理）
- [ ] Hermes AIAgent 作为 Python 库内嵌（`from hermes import AIAgent`），非独立进程
- [ ] Agent 配置通过 3 层模型注入：L1 业务层 → L2 平台层 → L3 Hermes 运行时
- [ ] Agent 池支持懒初始化 + 空闲回收（TTL 1 小时）
- [ ] 所有 Agent 调用必须经过 Hermes Runtime Orchestrator，不得直接调用 AIAgent

### 3.2 Pipeline + EventBus
- [x] 消息处理采用 Pipeline 模式（3-Phase 线性调度模型: Phase 1 Pre-stages, Phase 2 AgentExecute, Phase 3 Post-stages）
- [x] 组件间通信采用 EventBus（`asyncio.Queue` 实现）
- [ ] Pipeline Stage 通过 `@register_stage` 装饰器注册，支持动态插拔
- [ ] EventBus 是所有消息的唯一入口：平台消息 → EventBus → Pipeline → Agent
- [ ] Pipeline 至少包含 9 个 Stage：RateLimit → InputFilter → IntentRouter → RAGRetrieval → AgentExecute → OutputFilter → CitationInject → AuditLog → Respond
- [ ] 每个 Stage 设置独立超时（默认 30s），超时后跳过该 Stage 并记录告警
- [ ] 熔断机制：单个 Stage 连续失败 3 次后自动熔断，5 分钟后自动恢复
- [ ] Stage 支持短路：调用 `event.stop_propagation()` 可终止后续 Stage 执行

### 3.3 Agent Runner 策略模式
- [ ] 抽象 `AgentRunner` 接口，支持 Hermes / Dify / Coze 多执行后端
- [ ] 通过 `agent.runner_type` 字段选择 Runner 实现
- [ ] 默认 Runner 为 Hermes AIAgent（`runner_type = "hermes"`）
- [ ] Runner 切换不中断平台运行

### 3.4 多通道
- [x] 通过 Hermes Gateway 支持多 IM 平台接入（飞书/钉钉/企微/Slack/Telegram/Email）
- [x] 支持 3 种路由策略：固定绑定 / 意图路由 / @提及路由
- [ ] 每条通道绑定唯一 Agent（固定绑定为默认策略）
- [ ] 所有通道的消息统一进入 EventBus，不区分来源

### 3.5 工作流编排
- [x] DAG 工作流通过 ACP 协议驱动 Agent 间通信
- [x] 支持串行/并行/条件分支/人工审批 4 种节点类型
- [x] 跨 Agent 数据传递：v1.0 摘要传递，v1.1+ Session Forking

### 3.6 RAG 知识库
- [x] 主存储：Chroma（向量检索）
- [x] 稀疏检索：BM25（主路径 SQLite FTS5 持久化索引，回退 `rank_bm25` 内存索引。索引通过 BM25PersistenceManager 管理，支持 JSON 序列化和启动时异步加载）
- [x] 融合策略：RRF（Reciprocal Rank Fusion，k=60）
- [ ] 默认嵌入模型：`all-MiniLM-L6-v2`（通过 Sentence-Transformers 运行），可选对接 LLM Embedding API
- [ ] RAG 检索结果必须标注来源 `[来源: 文档名 第N段]`
- [ ] 检索必须在 Pipeline Stage 中执行，不在 Agent 内部自检索

### 3.7 AI 评估体系
- [ ] 离线评估：对每个 Agent 模板构建 ≥ 20 条角色测试用例
- [ ] 在线监控：检索延迟 > 3s / 用户评分 < 60% / 转人工率 > 40% 触发告警
- [ ] Pipeline 监控埋点（参考 architecture-design.md 指标表）：
  - [ ] RateLimitStage：被限流请求数/秒 > 100/s 持续 5 分钟告警
  - [ ] RAGRetrievalStage：检索延迟 p95 > 3s 告警
  - [ ] AgentExecuteStage：LLM 调用失败率 > 5% 持续 5 分钟告警
  - [ ] AgentExecuteStage：单次 Agent 调用延迟 p99 > 10s 告警
  - [ ] AuditLogStage：用户满意率 < 60% 持续 1 小时告警
  - [ ] 转人工率（全局）> 30% 告警
  - [ ] 工作流执行失败率 > 10% 每日统计
- [ ] Prometheus 指标暴露端点 `/metrics`，使用 prometheus_client（Counter/Histogram/Gauge）
- [ ] 模型漂移检测：每周运行一次标准测试集评估，KL 散度 > 0.1 或 PSI > 0.1 告警
- [ ] 自动回退：指标下降 > 5% 时自动回退到上一版本配置
- [ ] 数据标注：标注一致率 (Kappa) > 0.8，标注误差 < 0.5 分

### 3.8 置信度与容错
- [ ] 置信度阈值系统：≥ 0.8 自信回复 / 0.4-0.6 黄色提示 / < 0.4 转人工
- [ ] 引入 0.55-0.65 滞后区间（Hysteresis）避免阈值抖动：
  - [ ] 从高→低跨越时在 0.55 切换（0.62→0.58→0.56→0.54 触发切换）
  - [ ] 从低→高跨越时在 0.65 切换（0.52→0.58→0.62→0.66 触发切换）
- [ ] 连续 3 次转人工后跳过置信度判断，直接转人工（`MAX_CONSECUTIVE_TRANSFER = 3`）
- [ ] 置信度路由作为独立 Pipeline Stage（`ConfidenceRouterStage`），在 AgentExecuteStage 之后、RespondStage 之前执行

---

## 4. 代码质量

- [ ] 单元测试覆盖率不低于 60%（pytest + coverage）
- [ ] 所有公开函数必须有类型注解和 docstring
- [x] Python 异步优先（async def / await）
- [x] Pydantic v2 用于数据验证
- [x] SQLAlchemy 2.0 async 用于数据库操作
- [x] 前端使用 TypeScript 严格模式
- [x] React 18 函数组件 + Hooks
- [x] Ant Design 5 组件库
- [ ] 所有新代码必须包含对应的 pytest / jest 测试
- [ ] AI 偏见审计为强制门禁：各群体准确率差距 < 5%
- [ ] Agent 理解率在不同用户水平（新手 vs 专家）差距 < 10%

---

## 5. 基础设施

- [x] 所有服务支持 Docker Compose 一键部署
- [x] 数据持久化在 Docker 挂载卷（`./data/`）
- [x] 配置项通过环境变量注入（`.env` 文件）
- [ ] 所有服务必须支持优雅关闭（Graceful Shutdown）
- [ ] 日志格式统一为结构化 JSON
- [ ] Hermes Gateway 平台凭证（飞书/Slack/Telegram 等）通过环境变量注入
- [ ] 支持热重载（`watchfiles` 监听配置/插件变更）
- [ ] 兼容性：Chrome/Firefox/Safari/Edge 最新 2 个大版本，最小分辨率 1280×720

### 5.1 数据层
- [x] SQLite 用于结构化业务数据
- [x] Chroma 用于向量存储（本地持久化）
- [x] Hermes State DB（`~/.hermes/`）用于 Agent 会话持久化
- [ ] 三库统一通过 Docker 挂载卷管理

### 5.2 第三方依赖
- [x] `hermes-agent` — Agent 运行时
- [x] `chromadb` — 向量检索
- [x] `rank-bm25` — 稀疏检索
- [x] `watchfiles` — 文件监听/热重载
- [x] `fastapi` — API 框架
- [x] `sqlalchemy[asyncio]` + `aiosqlite` — 数据库
- [x] `react` + `antd` — 前端框架
- [ ] `sse-starlette` — SSE 流式响应
- [ ] `sentence-transformers` — 本地嵌入模型
- [ ] `cryptography` — API Key 加密存储
- [ ] `python-docx` / `PyMuPDF` / `pandas` — 文档解析（DOCX/PDF/CSV）
- [ ] `langchain-text-splitters` — 文本切片

---

## 6. AI 行为约束

- [x] Agent 通过 System Prompt 定义角色和行为
- [x] Agent 不确定时必须诚实告知，不得编造信息
- [x] LLM 调用失败时必须有降级响应（不可抛出未处理异常）
- [x] 所有 Agent 调用必须记录审计日志
- [ ] Prompt 注入检测规则库初始覆盖 10-15 种攻击模式
- [ ] Agent 输出敏感信息脱敏规则至少覆盖：手机号、身份证、银行卡、API Key
- [ ] Agent 回复必须携带模型版本 hash 和 Prompt 版本号（可追溯性）
- [ ] 偏见审计每个里程碑至少执行一次

---

## 7. 本宪法的使用方式

1. **项目尚未启动**：本宪法基于 PRD v2.1 和 architecture-design.md 编写，定义了新项目的架构约束
2. **所有 Spec 默认继承**：每个 Spec 无需重复声明宪法已包含的约束
3. **Spec 与宪法冲突时，宪法优先**
4. **架构设计参考**：架构细节（C4 模型、数据流、ADRs、质量属性权衡、部署视图）以 architecture-design.md 为准，本宪法不重复
5. **AI 行为规范**：AI 在开始任何开发工作前必须先加载本文件和 architecture-design.md
6. **定期回顾**：每月回顾一次，更新过时约束

---

## 8. UI/UX 设计约束

### 8.1 设计系统
- [ ] 全局主题通过 Ant Design 5 `ConfigProvider` 统一配置，引用 `ui-ux-design.md` §3 的 ThemeConfig
- [ ] 主色 `#2563EB`，强调色 `#F97316`，语义色：成功 `#10B981` / 警告 `#F59E0B` / 错误 `#DC2626`
- [ ] 间距基于 8px 网格，字体使用 `Plus Jakarta Sans` 或 `Inter` 后备
- [ ] 全局布局：侧边栏 240px（收起态 80px）+ 顶栏 56px + 内容区自适应

### 8.2 页面规范（对应 ui-ux-design.md §4）
- [ ] P01 Dashboard：KPI 行 + 双栏布局（图表 + 最近对话 + 快速操作）
- [ ] P02 Agent 列表：搜索/筛选栏 + 统计条 + 表格（含状态指示器）
- [ ] P03 Agent 创建/编辑：三步向导（基础设置 → 模型配置 → 知识库绑定）
- [ ] P04 对话界面：Header + 消息列表 + 输入区 + 引用来源面板
- [ ] P05 知识库管理：卡片/列表视图切换 + 文档树 + 上传区
- [ ] P06 设置页：左侧导航 + 右侧内容区

### 8.3 组件规范
- [ ] Agent 状态指示器：在线 `#10B981` / 离线 `#94A3B8` / 错误 `#DC2626` / 暂停 `#F59E0B`
- [ ] 消息气泡：用户靠右（主色背景）/ AI 靠左（灰底）/ 系统居中（弱化）
- [ ] 表格行高 44px，列头灰底 `#F8FAFC`，悬停行 `#F1F5F9`
- [ ] 空状态统一使用 Ant Design `Empty` 组件 + 引导 CTA
- [ ] 加载状态：Skeleton（页面初次）/ Spin（操作中）/ Progress（文件上传）/ 自定义（AI 思考）

### 8.4 交互规范
- [ ] SSE 流式展示：前端使用 `fetch + ReadableStream` 逐 chunk 渲染
- [ ] 消息渲染：使用 `react-markdown` + `remark-gfm` 支持表格/代码块/列表
- [ ] 引用来源：回复中以 `[1]` 上标形式嵌入，Hover 显示来源卡片
- [ ] 搜索输入：300ms debounce 后触发
- [ ] 操作确认：删除需 `Modal.confirm`，表单离开未保存需提示
- [ ] 错误反馈：4xx/5xx 用 `message.error` + 重试按钮，SSE 断连用顶部警告条 + 自动重连
- [ ] 敏感操作：批量删除/停止 Agent 需二次确认
- [ ] 置信度提示：≥0.8 正常 / 0.4-0.6 黄色提示条 + 转人工按钮 / <0.4 红色提示条 + 自动转接

### 8.5 前端技术选型
- [ ] 前端框架：React 18 + TypeScript 严格模式 + Vite 5
- [ ] UI 库：Ant Design 5 + `@ant-design/icons`
- [ ] 路由：React Router v6（嵌套路由 + AuthGuard）
- [ ] 状态管理：Zustand v4（客户端状态）+ React Query/TanStack Query（服务端状态）
- [ ] HTTP 客户端：ky（基于 fetch，原生支持 ReadableStream）
- [ ] 表单校验：Ant Design Form + Zod schema（前后端共享校验逻辑认知）
- [ ] 消息渲染：`react-markdown` + `remark-gfm` + `react-syntax-highlighter`
- [ ] DAG 画布：React Flow (xyflow) v12（Sprint 2 引入，Sprint 1 安装依赖）
- [ ] 图表：`chart.js` + `react-chartjs-2`（Dashboard 使用）
- [ ] 测试：Vitest + React Testing Library
- [ ] 代码规范：ESLint + Prettier
- [ ] 包管理：npm

### 8.6 响应式与兼容性
- [ ] Sprint 1 优先保证 LG（≥992px）以上体验，MD（≥768px）以上可用
- [ ] 最小分辨率 1280×720
- [ ] 兼容 Chrome/Firefox/Safari/Edge 最新 2 个大版本
- [ ] WCAG AA 色彩对比度 4.5:1，支持键盘导航
- [ ] 暗色模式 Sprint 1 不实现，预留 CSS 变量切换路径

---

## 附录：变更记录

| 日期 | 版本 | 变更内容 | 变更人 |
|------|------|---------|--------|
| 2026-05-20 | v1.0 | 基于 code v0.2.0 + PRD v1.0 初始版本 | AI PM |
| 2026-05-21 | v2.0 | 重写：PRD v2.0 架构（Hermes 集成 + AstrBot Pipeline/EventBus + BM25 + Agent Runner） | AI PM |
| 2026-05-21 | **v2.1** | 新增：A/B 测试 API 规范、红队测试门禁、隐私合规约束、置信度阈值系统、AI 评估体系（漂移检测/标注质量/偏见审计）、兼容性要求、数据保留策略、可追溯性约束 | AI PM |
| 2026-05-21 | **v2.2** | 对齐 architecture-design.md：修复错误格式约束、新增标准错误码表(§1.5)、增强置信度滞后区间细节(§3.8)、补充 Pipeline 监控埋点指标(§3.7)、补充 Bearer Token 鉴权约束(§2.1)、新增用法中引用 architecture-design.md(§7) | AI PM |
| 2026-05-21 | **v2.3** | 对齐 PRD v2.1 + ui-ux-design.md v1.0：新增 SSE 实现约束 sse-starlette 和 POST 方法(§1.3)、文档处理约束(§2.1)、Pipeline 超时/熔断/短路机制(§3.2)、默认嵌入模型 all-MiniLM-L6-v2(§3.6)、新增 §8 UI/UX 设计约束完整章节（设计系统/页面规范/组件规范/交互规范/前端技术选型/响应式兼容性）、补充依赖项(§5.2) | AI PM |
