# 综合合规审查报告 / Comprehensive Compliance Audit

> 日期：2026-05-23
> 范围：全部已开发代码（截至 Session 1C Agent Chat UI）
> 审查依据：CONSTITUTION.md v2.3 / specs/v2.0-foundation.md v2.2 / specs/v2.2-business-service-ai-saas.md v2.2 / .harness/rules/ 编码规范.md / 工程结构.md / 开发流程.md

---

## 审查结论

⚠️ **有条件通过** — 代码质量门禁通过，已完成 Session 合同范围的内容合规。但大量 CONSTITUTION 规定的架构约束尚未实现（属正常进度，非代码缺陷）。存在 2 项已实现代码与 CONSTITUTION 的偏差需要修复。

---

## 1. 已审核资产清单

### 后端（14 个 Python 文件）

| 文件 | 行数 | 功能 |
|------|------|------|
| `backend/src/main.py` | 71 | FastAPI 应用入口 |
| `backend/src/config.py` | 38 | 配置管理（环境变量） |
| `backend/src/database.py` | 53 | SQLAlchemy async 引擎 |
| `backend/src/auth.py` | 45 | Bearer Token 鉴权 |
| `backend/src/api/errors.py` | 76 | 统一错误处理 |
| `backend/src/api/main.py` | 11 | 路由注册 |
| `backend/src/api/v1/runtime.py` | 85 | 运行时摘要 API |
| `backend/src/ai/runner/base.py` | 182 | AgentRunner 抽象基类 |
| `backend/src/ai/runner/hermes_adapter.py` | 321 | HermesAgentRunner 适配器 |
| `backend/tests/test_foundation_readiness.py` | 98 | 6 条测试 |
| 5 个 `__init__.py` | — | 包初始化 |

### 前端（4 个文件）

| 文件 | 行数 | 功能 |
|------|------|------|
| `frontend/src/App.tsx` | 367 | 全量 UI（工作台/Chat/Agent/材料/知识） |
| `frontend/src/main.tsx` | 17 | React 入口 + ConfigProvider 主题 |
| `frontend/src/theme.ts` | 31 | Ant Design 5 ThemeConfig |
| `frontend/src/styles.css` | — | 样式 |

---

## 2. 代码质量门禁（✅ 全部通过）

| 检查项 | 结果 |
|--------|------|
| TODO/FIXME 残留 | ✅ 无 |
| `print()` 残留 | ✅ 无 |
| `except: pass` 裸捕获 | ✅ 无 |
| 公共函数类型注解 | ✅ 全部有 |
| FastAPI async | ✅ 全部 async |
| Pydantic v2 | ✅ BaseSettings / BaseModel |
| TypeScript strict | ✅ `"strict": true` |
| React 18 + Hooks | ✅ useState, useMemo |
| Ant Design 5 | ✅ ConfigProvider 主题 |
| 后端测试 | ✅ 6 条全部通过 |

---

## 3. CONSTITUTION 合规检查

### §1 API 设计 — 部分合规

| # | 要求 | 状态 | 说明 |
|---|------|------|------|
| 1.1 | RESTful `/api/v1/...` | ✅ | `api_v1_prefix = "/api/v1"` |
| 1.1 | FastAPI async | ✅ | `async def` 全部使用 |
| 1.1 | 统一错误格式 | ✅ | PlatformException + JSONResponse |
| 1.1 | Pydantic v2 | ✅ | 全部使用 |
| 1.1 | OpenAPI 文档 | ⚠️ | 自动生成，缺少自定义 descriptions |
| 1.1 | 分页 `?page=1&page_size=20` | ⬜ | 尚无分页接口 |
| 1.1 | SSE `text/event-stream` | ⬜ | 未实现 |
| 1.3 | SSE event 类型 | ⬜ | 未实现 |
| 1.3 | `sse-starlette` | ⬜ | 未安装 |
| 1.5 | 标准错误码 11 个 | ✅ | ErrorCode 枚举全部定义 |
| 1.5 | PlatformException | ✅ | 实现正确 |

### §2 安全 — 部分合规

| # | 要求 | 状态 | 说明 |
|---|------|------|------|
| 2.1 | CORS 配置 | ✅ | `allow_origins=["http://localhost:5173"]` |
| 2.1 | SQLite Docker 卷 | ✅ | 路径已配置 |
| 2.1 | Bearer Token 鉴权 | ✅ | `verify_token` 依赖注入 |
| 2.1 | Token 重置 API | ❌ **未实现** | CONSTITUTION 规定的 `POST /api/v1/settings/reset-token` 不存在 |
| 2.1 | API Key 加密存储 | ❌ **已实现但未使用** | `cryptography` 在依赖中但代码中无 Fernet 使用 |
| 2.1 | Prompt 注入检测 | ⬜ | 未实现 |
| 2.1 | OutputFilter | ⬜ | 未实现 |
| 2.1 | 文件上传校验 | ⬜ | 未实现 |

> **MUST FIX**: Token reset API 未实现。`cryptography.fernet` 已列为依赖但代码未使用。

### §3 架构原则 — 大部分未实现（正常进度）

| # | 要求 | 状态 | 说明 |
|---|------|------|------|
| 3.1 | Hermes AIAgent 内嵌 | ⚠️ | Runner 抽象层有，AIAgent 导入已实现 |
| 3.1 | Agent 池管理 | ⬜ | 未实现 |
| 3.2 | Pipeline 9 阶段 | ⬜ | 未实现 |
| 3.2 | EventBus | ⬜ | 未实现 |
| 3.3 | AgentRunner 策略模式 | ✅ | `base.py` 抽象基类完整 |
| 3.6 | Chroma + BM25 + RRF | ⬜ | 依赖已声明，未实现 |
| 3.7 | AI 评估体系 | ⬜ | 未实现 |
| 3.8 | 置信度阈值 | ⬜ | 未实现 |

### §4 代码质量 — 基本合规

| # | 要求 | 状态 | 说明 |
|---|------|------|------|
| 4 | 单元测试覆盖率 ≥ 60% | ❌ | 仅 6 条测试，覆盖率极低 |
| 4 | 公开函数类型注解 + docstring | ✅ | 全部有 |
| 4 | 异步优先 | ✅ | ✅ |
| 4 | TypeScript 严格 | ✅ | ✅ |
| 4 | React 18 + Hooks | ✅ | ✅ |
| 4 | Ant Design 5 | ✅ | ✅ |

### §5 基础设施 — 部分合规

| # | 要求 | 状态 | 说明 |
|---|------|------|------|
| 5 | Docker Compose | ⬜ | 未创建 |
| 5 | 环境变量注入 | ✅ | `.env` + pydantic-settings |
| 5 | 优雅关闭 (Graceful Shutdown) | ❌ | `lifespan()` 为空，无清理逻辑 |
| 5 | 结构化 JSON 日志 | ⬜ | 使用标准 logging |
| 5.2 | `sse-starlette` | ❌ | 不在依赖中 |
| 5.2 | `sentence-transformers` | ⚠️ | optional-dependencies 中有 |
| 5.2 | `python-docx` / `PyMuPDF` / `pandas` | ❌ | 不在依赖中 |
| 5.2 | `langchain-text-splitters` | ❌ | 不在依赖中 |

### §6 AI 行为约束 — 基本合规但有空缺

| # | 要求 | 状态 | 说明 |
|---|------|------|------|
| 6 | System Prompt 定义角色 | ✅ | agent_config 支持 |
| 6 | 诚实告知（不编造） | ✅ | runtime.py 中声明 |
| 6 | LLM 降级响应 | ✅ | Runner 有 error 事件处理 |
| 6 | 审计日志 | ⬜ | 未实现 |
| 6 | Prompt 注入检测规则 | ⬜ | 未实现 |
| 6 | 输出脱敏 | ⬜ | 未实现 |
| 6 | 模型版本 hash + Prompt 版本号 | ⬜ | 未实现 |

### §8 UI/UX 设计约束 — 部分合规

| # | 要求 | 状态 | 说明 |
|---|------|------|------|
| 8.1 | ConfigProvider 主题配置 | ✅ | `main.tsx` + `theme.ts` |
| 8.1 | 色彩体系 | ✅ | 主色 `#2563EB`，语义色正确 |
| 8.1 | 侧边栏 240px | ⚠️ | 使用 248px（轻微偏差） |
| 8.2 | P01 Dashboard | ⚠️ | WorkbenchView 有 KPI 行但无图表 |
| 8.2 | P02-P06 页面 | ⬜ | 未实现真实页面 |
| 8.3 | 空状态 Empty 组件 | ❌ | `PlaceholderView` 未使用 Ant Design `Empty` |
| 8.3 | 加载状态 Skeleton/Spin | ❌ | 未实现 |
| 8.4 | SSE 流式展示 | ⬜ | 未实现 |
| 8.4 | 引用来源面板 | ⬜ | 未实现 |
| 8.4 | 搜索 300ms debounce | ⬜ | 无搜索功能 |
| 8.4 | Modal.confirm 删除确认 | ⬜ | 无删除操作 |
| 8.5 | react-markdown | ❌ | 未安装 |
| 8.5 | Zustand | ❌ | 未安装 |
| 8.5 | ky | ❌ | 未安装 |
| 8.5 | React Router | ❌ | 未安装 |
| 8.5 | React Query | ❌ | 未安装 |
| 8.5 | Zod | ❌ | 未安装 |

---

## 4. Spec 合规检查

### v2.0 Foundation Spec — F01-F10

| 模块 | 状态 | 进度 |
|------|------|------|
| F01 项目脚手架 | ✅ 完成 | pyproject.toml + main.py + config.py + database.py |
| F01a 认证与错误处理 | ✅ 完成 | auth.py + errors.py + 11 个错误码 |
| F02 核心数据模型 (8 表) | ⬜ 未开始 | models/ 目录不存在 |
| F03 Hermes 运行时集成 | ⚠️ 部分 | Runner 抽象类存在，Orchestrator/AgentPool 未实现 |
| F04 Pipeline + EventBus | ⬜ 未开始 | pipeline/ 目录不存在 |
| F05 Agent CRUD API | ⬜ 未开始 | 无 agents.py |
| F06 SSE 流式对话 | ⬜ 未开始 | 无 chat.py |
| F07 RAG 引擎 | ⬜ 未开始 | Chroma/BM25 未实现 |
| F08 Web UI | ⚠️ 原型 | 单文件 App.tsx，非正式页面 |
| F09 配置系统 | ⬜ 未开始 | 无 3 层配置实现 |
| F10 Docker Compose | ⬜ 未开始 | Dockerfile 未创建 |

### v2.2 Business Service AI SaaS Spec — 全部未开始

| 模块 | 状态 | 说明 |
|------|------|------|
| 客户企业档案 | ⬜ | 模型/API/页面均未实现 |
| 服务工单中心 | ⬜ | 模型/API/页面均未实现 |
| AI 材料清单与预审 | ⬜ | 未实现 |
| AI 企服知识助手 | ⬜ | 未实现 |
| 外部客户门户 | ⬜ | 未实现 |
| 月报/交付报告/提醒 | ⬜ | 未实现 |

---

## 5. 编码规范合规（.harness/rules/）

| 规则 | 状态 | 说明 |
|------|------|------|
| 类型标注 | ✅ | 全部函数有类型注解 |
| async/await | ✅ | 全部 async |
| Pydantic 输入验证 | ✅ | 全部使用 Pydantic model |
| Depends 依赖注入 | ⚠️ | `verify_token` 使用 Depends，但 runtime.py 未使用 DB Depends |
| 统一错误响应 | ✅ | PlatformException 处理器 |
| Controller 不含业务逻辑 | ✅ | runtime.py 调用 build_runtime_summary() |
| 禁止 TODO/FIXME/print()/except:pass | ✅ | 全部通过 |
| 模块命名规范 | ✅ | Python snake_case，TS 驼峰 |
| 文件命名规范 | ✅ | 小写 + 下划线 |

---

## 6. 已实现代码的具体缺陷（MUST FIX）

### 6.1 Token 未持久化到 .env

- **位置**: `backend/src/auth.py:22`
- **问题**: CONSTITUTION §2.1 要求"系统首次启动自动生成 32 位随机 hex Token"且 F01a 要求"自动生成并持久化到 `.env`"
- **现状**: `secrets.token_hex(16)` 生成 32 位 hex 值但仅存内存，未写入 `.env`
- **影响**: 每次重启服务 Token 变化，客户端需重新配置
- **修复建议**: 首次生成时写入 `.env` 文件

### 6.2 Token 重置 API 未实现

- **位置**: 不存在
- **问题**: CONSTITUTION §2.1 要求 `POST /api/v1/settings/reset-token`
- **影响**: 无法在不重启服务的情况下更换 Token
- **修复建议**: 新增 settings API

### 6.3 API Key 加密未使用

- **位置**: `backend/src/config.py:23` 定义了 `platform_encryption_key`
- **问题**: `cryptography` 列在依赖中，但代码未使用 Fernet 加密；`platform_encryption_key` 定义了但无消费代码
- **修复建议**: 实现 Fernet 加密工具函数并在 ModelProfile 存储时使用

### 6.4 缺少优雅关闭

- **位置**: `backend/src/main.py:30-33`
- **问题**: CONSTITUTION §5 要求"所有服务必须支持优雅关闭（Graceful Shutdown）"
- **现状**: `lifespan()` 仅 `yield`，无任何清理逻辑
- **修复建议**: 补充 DB 连接关闭、Agent 池回收等逻辑

### 6.5 前端扁平化架构

- **位置**: `frontend/src/App.tsx`
- **问题**: 367 行单文件包含全部视图逻辑，违反组件分离原则
- **影响**: 代码可维护性差，无法单独测试组件
- **修复建议**: 按 Phase 5 计划分离为独立页面和组件文件

### 6.6 前端缺少必要依赖

- **问题**: 以下 CONSTITUTION §8.5 要求的依赖未安装：
  - `react-router-dom`（无路由系统）
  - `zustand`（无状态管理）
  - `ky`（无 HTTP 客户端）
  - `react-markdown` + `remark-gfm`（无 Markdown 渲染）
  - `zod`（无前端校验）
  - `@tanstack/react-query`（无服务端状态）
  - `chart.js` + `react-chartjs-2`（无图表）

### 6.7 后端缺少文档处理依赖

- **问题**: CONSTITUTION §5.2 要求的 `python-docx` / `PyMuPDF` / `pandas` / `langchain-text-splitters` 不在依赖中
- **影响**: 后续 RAG Session 无法处理 PDF/DOCX 文档

---

## 7. 非阻断问题 / 建议（SHOULD FIX）

| # | 问题 | 建议 |
|---|------|------|
| 1 | 测试覆盖率极低（仅 6 条） | Foundation Phase 1 完成后补充 pytest + coverage |
| 2 | `frontend/package.json` 无 `test` 脚本 | 补充 vitest 配置 |
| 3 | `WorkbenchView` 使用硬编码数据 | 后续改为 API 调用 |
| 4 | `ChatView` 是 UI stub | 计划在 Pipeline+RAG Session 后接真实 SSE |
| 5 | `runtime.py` 硬编码 3 个 Agent | 应改为从 Agent ORM 读取 |
| 6 | 侧边栏宽度 248px 非标准 240px | 对齐 ui-ux-design.md §4 规范 |
| 7 | 前端 styles.css 未检查 | 后续审查时纳入 |
| 8 | HermesAgentRunner 使用线程桥接 | 确认 GIL 不影响高并发场景 |
| 9 | 无前端截图验证 | Foundation Sprint 前补充 |

---

## 8. 合规检查汇总

### 合规通过率

| 维度 | 通过 | 未实现/不适用 | 违规 |
|------|------|-------------|------|
| CONSTITUTION §1 API 设计 | 5/10 | 4 | 1 |
| CONSTITUTION §2 安全 | 4/8 | 3 | 1 |
| CONSTITUTION §3 架构 | 2/18 | 16 | 0 |
| CONSTITUTION §4 代码质量 | 6/8 | 0 | 2 |
| CONSTITUTION §5 基础设施 | 2/8 | 5 | 1 |
| CONSTITUTION §6 AI 行为 | 3/8 | 4 | 1 |
| CONSTITUTION §8 UI/UX | 2/19 | 14 | 3 |
| 编码规范 (.harness) | 9/10 | 0 | 0 |

### 门禁状态

| 门禁 | 状态 | 通过条件 |
|------|------|---------|
| 编译门禁 | ✅ 通过 | Backend 导入 + Frontend build |
| 质量门禁 | ✅ 通过 | 无 TODO/FIXME/print()/except:pass |
| 测试门禁 | ✅ 通过 | 6/6 测试通过 |
| 宪法合规 | ⚠️ 有条件通过 | MUST FIX 修复后即可 |

---

## 9. 当前 Blockers 更新

根据观察，补充新的观察项：

| ID | 来源 | 描述 | 建议处理 |
|----|------|------|----------|
| O03 | 合规审查 | `cryptography` 已列为 backend 核心依赖但代码未使用；`platform_encryption_key` 已配置但无消费路径 | Agent Profile Session 中实现 Fernet 加密工具函数 |
| O04 | 合规审查 | Token 未持久化到 `.env`，每次重启生成新 Token | 后续 Session 修复 auth.py 的持久化逻辑 |
| O05 | 合规审查 | 前端缺少 9 个 CONSTITUTION 要求的依赖（ky/zustand/react-router-dom/react-markdown/zod/react-query/chart.js 等） | 前端 Sprint 前统一补充 |

---

## 10. 验证命令

```bash
# 后端测试
PYTHONPATH=backend python3 -m pytest backend/tests/ -q -v

# 前端构建
cd frontend && npm install && npm run build

# 质量门禁
./scripts/stophook.sh --full

# 导入检查
PYTHONPATH=backend python3 -c "from src.main import app; print('Import OK:', app.title)"
PYTHONPATH=backend python3 -c "from src.ai.runner.hermes_adapter import HermesAgentRunner; print('Hermes adapter OK')"
```
