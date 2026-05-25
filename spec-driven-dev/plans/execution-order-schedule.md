# 开发执行顺序与排期 / Execution Order & Schedule

> 本文档回答：**AI Agent 驱动开发如何最优执行本项目？如何利用 ai-dev-factory + harness-engineering 两个技能协同开发？**
> 关联：CONSTITUTION v2.3 → specs/v2.0-foundation.md + specs/v2.0-ui-ux-design.md + specs/v2.2-business-service-ai-saas.md → plans/v2.0-foundation-plan.md + plans/v2.2-business-service-ai-saas-plan.md → tasks/v2.0-foundation-tasks.md + tasks/v2.2-business-service-ai-saas-tasks.md
> 版本：v2.2（企服 AI SaaS 主线补充） | 生成日期：2026-05-22 | 最后修订：2026-05-23

---

## 1. Agentic Engineering 可行性评估

### 结论：✅ 可行，条件充分

本项目**完全适合**使用 AI Agent（Claude Code）驱动开发。理由如下：

| 维度 | 评估 | 说明 |
|------|------|------|
| **Spec 完备性** | ✅ | CONSTITUTION v2.3 + 5 份 Spec + 3 份 Plan + Tasks 四层文档齐全 |
| **任务粒度** | ✅ | 24 个原子任务，每个 ≤45 分钟，验收条件可操作 |
| **技术栈成熟度** | ✅ | FastAPI + React + Ant Design + SQLAlchemy 均为 AI 训练数据中的高频框架 |
| **Hermes 风险** | ⚠️ | Hermes Agent v0.14 是唯一非主流依赖，需优先验证 |
| **架构复杂度** | ⚠️ | Pipeline 3-Phase + EventBus 需要精确实现 |
| **两大 skill 辅助** | ✅ | ai-dev-factory（编排）+ harness-engineering（质量门禁）已就绪 |

### v2.0 优化要点

| # | 优化项 | v1.0 问题 | v2.0 改进 |
|---|--------|----------|-----------|
| 1 | **角色分离** | 6 个 Session 全部是"编码者自审"，违反 harness-engineering 核心原则 | 每个 Phase 后增加独立 Review Session，编码者不自审 |
| 2 | **Hermes 优先** | Session 2 把最高风险任务(2.1 Hermes)放在最后执行 | Hermes 移到 Session 2 最前面，失败可及早止损 |
| 3 | **Session 3 拆分** | Phase 3+4 共 7 个任务 ~3h，上下文超预算 | 拆为 Session 3A(API) + Session 3B(RAG)，各 ~1.5h |
| 4 | **Session 4 拆分** | Phase 5 全部 7 个任务 ~5h，极高上下文溢出风险 | 拆为 Session 4A(骨架) + 4B(Agent页) + 4C(对话+知识库) |
| 5 | **集成测试独立** | 集成测试挤在 Session 5 的 Docker 阶段 | 新增 Session INT 独立做全链路集成测试 |
| 6 | **状态追踪** | 只靠 AUDIT-TRACKER.md 手动更新 | 引入 ai-dev-factory state.json 自动追踪 |
| 7 | **阻塞传递** | Session 间阻塞信息无传递机制 | 新增 `blockers.md` 文件记录跨 Session 问题 |
| 8 | **Skill 调用指引** | 未提及 skill 使用方式 | 每个 Session 标注应调用哪个 skill 及参数 |
| 9 | **TASK_CONTRACT** | 任务完成定义模糊，Agent 不知道何时该停 | 引入合同模板，每个 Session 生成合同，用 StopHook 自检 |
| 10 | **Compaction 保护** | compaction 后 Agent 丢失任务状态 | 启动协议要求 compaction 后重新读取合同 |
| 11 | **测试门禁明确化** | 验收条件缺少具体测试计数 | 每个后端任务标注"至少 X 条测试全部通过" |
| 12 | **截图验证** | 前端验收纯目视，缺少具体截图要求 | 每个前端任务标注"截图验证 XX 界面" |

---

## 2. 开发顺序总览（v2.0 优化版）

```
Phase 1 骨架 ──→ Phase 2 Hermes ──→ Phase 3 API ──→ Phase 4 RAG
  (P0, ~2.5h)      (P0, ~3h)          (P0, ~1.5h)     (P0, ~1.5h)
      │                                                       │
      ├── Phase 5.1 前端骨架 (P1, ~1.5h) ←────────────────────┘
      ├── Phase 5.2 Agent页 (P1, ~1.5h)     (与 Phase 2-4 并行)
      ├── Phase 5.3 对话+知识库 (P1, ~2h)   (依赖后端 SSE API)
      │
      ├── Phase 6 Docker (P1, ~1h)  ←── 代码全部就绪
      │
      └── 集成测试 (P0, ~1h)         ←── 所有 Phase 就绪后
```

**v2.0 核心原则**：
- **角色分离**：每个 Phase 的编码 Session 和 Review Session 必须分离，同一 AI 不编码不自审
- **Hermes 先行**：Phase 2 中 Hermes 集成作为第一任务，失败及早止损
- **上下文预算**：每个 Session 的 AI 执行时间 ≤ 2h，避免上下文溢出
- **质量门禁程序化**：每个 Session 的退出条件必须是可执行验证命令，非人工目视
- **集成测试最后**：所有代码就绪后，独立 Session 运行全链路端到端测试

---

## 3. Session 级执行计划（v2.0 优化版，11 个 Session）

### 约定

| 规则 | 说明 |
|------|------|
| **Session 类型** | 编码(C) / 审查(R) / 集成(I) / 部署(D)，见 Session ID 后缀 |
| **Skill 调用** | 每个 Session 标注应调用哪个 skill（非强制，但推荐） |
| **上下文预算** | 每个 Session 加载文件不超过 6 个，超过者需确认 |
| **结束协议** | 必须通过 `./scripts/stophook.sh` 全部检查 + 截图验证（前端 Session）才能标记 Completed |
| **阻塞传递** | 未解决问题写入 `spec-driven-dev/blockers.md`，下一 Session 自动加载 |
| **Compaction 保护** | Context 压缩后必须重新读取合同文件和 blockers.md 恢复状态 |
| **TASK_CONTRACT** | 每个 Session 从 `.harness/templates/TASK_CONTRACT.template.md` 生成合同，指定测试门禁和完成信号 |

### Session 0：环境验证（15 min）

**目标**：验证 vendored Hermes API 契约 + 关键依赖安装

> **ADR-007**：Hermes 已 vendor 到 `.hermes/`，不走 pip。验证直接从 repo 导入。

**加载文件**：
1. `CONSTITUTION.md`
2. `specs/v2.0-foundation.md`
3. `backend/src/ai/runner/hermes_adapter.py`（契约校验逻辑）
4. （如存在）`spec-driven-dev/blockers.md`

> **Compaction 指引**：如经历上下文压缩，重新加载以上文件后恢复执行。

**执行内容**：
```bash
# 验证 vendored Hermes API 契约（最高优先级）
python3 -c "
import sys, pathlib
sys.path.insert(0, '.hermes')
from run_agent import AIAgent
import inspect
sig = inspect.signature(AIAgent.__init__)
params = list(sig.parameters.keys())
print('Hermes OK, __init__ params:', len(params))
print('First 10:', params[:10])

# 验证适配器契约校验能通过
from backend.src.ai.runner.hermes_adapter import HermesAgentRunner
print('Hermes adapter contract validation: PASSED')
"

# 验证关键依赖
python3 -c "import fastapi, pydantic, sqlalchemy, chromadb; print('All deps OK')"

# 验证前端环境
python3 --version && node --version && npm --version
```

**交付物**：环境验证报告（Hermes API 签名、依赖版本）

**退出条件**：✅ Hermes 契约校验通过 + 适配器导入成功 → 进入 Session 1C
❌ Hermes 契约校验失败 → 检查 `.hermes/` 目录是否完整或版本是否变更，运行 `git diff .hermes/` 排查差异，更新适配器

---

### Session 1C：Phase 1 项目骨架（编码，~2.5h）

**Skill 建议**：直接引用 spec-driven-dev 文档（本 Session 无高风险任务，无需特殊 skill）

**加载文件**：
1. `CONSTITUTION.md`
2. `specs/v2.0-foundation.md`
3. `plans/v2.0-foundation-plan.md`（§Phase 1 文件清单）
4. `tasks/v2.0-foundation-tasks.md`（任务 1.1-1.6）
5. `plans/execution-order-schedule.md`
6. （生成位置）`spec-driven-dev/contracts/Session1C_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 4-6 项恢复任务上下文。

**执行任务**（按依赖顺序，1.1 和 1.2 可并行）：

| 顺序 | 任务 | 工时 | 风险 | 关键文件 | 说明 |
|------|------|------|------|----------|------|
| 1a | 1.1 后端项目初始化 | 30min | 低 | `pyproject.toml`, `main.py`, `config.py`, `database.py` | 与 1b 并行 |
| 1b | 1.2 前端项目初始化 | 30min | 低 | `package.json`, `vite.config.ts`, `main.tsx`, `App.tsx` | 与 1a 并行 |
| 2 | 1.5 Auth 中间件 | 20min | 低 | `auth.py` | 依赖 1a |
| 3 | 1.6 统一错误处理 | 15min | 低 | `api/errors.py` | 依赖 1a |
| 4 | 1.3 ORM 模型（8个） | 45min | 低 | `models/*.py` | 依赖 1a |
| 5 | 1.4 Pydantic Schema（6个） | 30min | 低 | `schemas/*.py` | 依赖 4 |

**验证门禁**：
```bash
# 后端可启动
cd backend && pip install -e . && uvicorn src.main:app --reload &
curl -s http://localhost:8000/docs | head -5

# Auth 拦截
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/agents
# 预期: 401

# Schema 验证
python3 -c "from src.schemas.agent import AgentCreate; a = AgentCreate(name='t', role_description='h'); print('OK')"

# 前端构建
cd frontend && npm install && npm run build
```

**退出条件**：✅ Swagger 可访问（200） + Auth 返回 401 + Schema 导入无错 + `npm run build` 无报错
**标记**：`AUDIT-TRACKER.md` Phase 1 编码完成
**阻塞写入**：如有任何问题写入 `blockers.md`

---

### Session 1R：Phase 1 代码审查（审查，~20min）

> **角色分离**：这是独立的审查 Session，同一 AI 不可同时做 Session 1C 和 1R

**Skill 建议**：单独打开新对话，不加 skill，直接用 code-audit 模式审查

**加载文件**：
1. `CONSTITUTION.md`（§4 代码质量约束）
2. `.harness/rules/编码规范.md`
3. Phase 1 所有产出的代码文件

**审查重点**：
- [x] 模型字段类型和约束是否与 Spec 一致
- [x] Schema Pydantic 验证是否正确
- [x] Auth 中间件是否安全（Token 生成、存储、验证）
- [x] 错误处理是否符合统一格式 `{"error": {"code": "...", ...}}`
- [x] 代码中无 `TODO`/`FIXME`/`print()`/`except: pass`

**退出条件**：✅ 无 MUST FIX 问题 → 标记 Phase 1 审核通过
❌ 有 MUST FIX → 回到 Session 1C 修复（最多 2 轮）

---

### Session 2C：Phase 2 Hermes 运行时 + Pipeline（编码，~3h）

**Skill 建议**：**调用 harness-engineering**，对任务 2.1 使用 **3d 多策略并行模式**

> **关键架构决策（ADR-007）**：Hermes 从 `.hermes/` vendor 源码导入，不走 pip。适配器 `backend/src/ai/runner/hermes_adapter.py` 包含启动时契约校验。

**加载文件**：
1. `CONSTITUTION.md`（§3.1-3.2 Hermes + Pipeline 约束）
2. `specs/v2.0-foundation.md`（§F03-F04）
3. `plans/v2.0-foundation-plan.md`（§Phase 2 文件清单）
4. `tasks/v2.0-foundation-tasks.md`（任务 2.1-2.5）
5. `architecture-design.md`（§4 核心组件设计 + ADR-007）
6. （生成位置）`spec-driven-dev/contracts/Session2C_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 4-6 项恢复任务上下文。

**执行任务**（⚠️ 2.1 提到最前面，及早验证 Hermes）：

| 顺序 | 任务 | 工时 | 风险 | 关键文件 | 执行方式 |
|------|------|------|------|----------|---------|
| **1** | **2.1 HermesRuntimeOrchestrator** | **45min** | **高** | `services/orchestrator.py`, `ai/agent_pool.py` | **harness-engineering 3d 多策略** |
| 2 | 2.2 配置映射 | 30min | 中 | `services/orchestrator.py` | 串行 |
| 3 | 2.3 EventBus | 20min | 低 | `pipeline/event_bus.py` | 串行 |
| 4 | 2.4 PipelineScheduler | 30min | 中 | `pipeline/scheduler.py`, `stage.py` | 串行 |
| 5 | 2.5 9 Stage 骨架 | 30min | 低 | `pipeline/stages/*.py` | 串行（可并行 10 个桩文件） |

**关于任务 2.1 的多策略执行**：
```
harness-engineering 3d 模式：
  Worker A: 性能优先 — 最小化 Agent 创建/回收延迟，使用 LRU Cache
  Worker B: 健壮性优先 — 最大化错误处理 + 边界检查 + 优雅降级
  Architect: 对比合并 → 以 Worker B 为基，合入 Worker A 的性能优化
```

**验证门禁**：
```bash
# Pipeline 执行验证
python3 -c "
import asyncio
from src.pipeline.scheduler import PipelineScheduler
from src.pipeline.event_bus import EventBus
async def test():
    bus = EventBus()
    sched = PipelineScheduler(bus)
    await sched.execute({'type': 'test', 'content': 'hello'})
    print('Pipeline OK')
asyncio.run(test())
"

# Hermes 集成验证（从 .hermes/ vendor 导入）
python3 -c "
import sys, pathlib
sys.path.insert(0, str(pathlib.Path('../../').resolve() / '.hermes'))
from run_agent import AIAgent
print(f'Hermes AIAgent imported from vendored source: {AIAgent.__name__}')

# 验证适配器契约校验
from backend.src.ai.runner.hermes_adapter import HermesAgentRunner
print('Hermes adapter contract validation: PASSED')
"
```

**退出条件**：✅ 9 Stage 按 3-Phase 顺序执行 + Orchestrator 可创建 Agent（或明确降级方案）
**标记**：`AUDIT-TRACKER.md` Phase 2 编码完成

---

### Session 2R：Phase 2 代码审查（审查，~25min）

**Skill 建议**：新对话，不加 skill

**审查重点**：
- [x] Hermes AIAgent 创建/回收是否正确
- [x] EventBus `asyncio.Queue` dispatch 循环是否正确
- [x] PipelineScheduler 3-Phase 调度顺序是否正确（Phase 1: 1-4 → Phase 2: 5 → Phase 3: 6-9）
- [x] Stage 超时/熔断/短路机制是否实现
- [x] 异步上下文管理器是否正确使用

**退出条件**：✅ 无 MUST FIX

---

### Session 3A：Phase 3 API 层（编码，~1.5h）

**Skill 建议**：调用 harness-engineering（3a 串行模式）

**加载文件**：
1. `CONSTITUTION.md`
2. `specs/v2.0-foundation.md`（§F05-F06 + §5 API 设计）
3. `tasks/v2.0-foundation-tasks.md`（任务 3.1-3.4）
4. `architecture-design.md`（§6 API 设计规范）
5. （生成位置）`spec-driven-dev/contracts/Session3A_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 3-5 项恢复任务上下文。

**执行任务**：

| 顺序 | 任务 | 工时 | 风险 | 关键文件 |
|------|------|------|------|----------|
| 1 | 3.1 Agent CRUD API | 30min | 低 | `api/v1/agents.py`, `services/agent_service.py` |
| 2 | 3.2 ModelProfile CRUD + 测试连接 | 30min | 中 | `api/v1/model_profiles.py` |
| 3 | 3.3 ToolsetProfile CRUD | 15min | 低 | `api/v1/toolset_profiles.py` |
| 4 | 3.4 SSE 流式对话 API | 30min | 中 | `api/v1/chat.py` |

**验证门禁**：
```bash
# Agent CRUD
curl -s -X POST http://localhost:8000/api/v1/agents \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"name":"test","role_description":"helper"}'

# SSE 流式（至少返回正确 Content-Type）
curl -s -N -X POST http://localhost:8000/api/v1/agents/1/chat/stream \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"message":"hello"}' | head -5
```

**退出条件**：✅ Agent/ModelProfile/Toolset CRUD 全链路 + SSE 返回 `text/event-stream`
**标记**：`AUDIT-TRACKER.md` Phase 3 编码完成

---

### Session 3B：Phase 4 RAG 引擎（编码，~1.5h）

**Skill 建议**：调用 harness-engineering（3a 串行模式）

**加载文件**：
1. `CONSTITUTION.md`（§3.6 RAG 约束）
2. `specs/v2.0-foundation.md`（§F07 RAG 引擎）
3. `tasks/v2.0-foundation-tasks.md`（任务 4.1-4.3）
4. `architecture-design.md`（§4.4 RAG 检索设计）
5. （生成位置）`spec-driven-dev/contracts/Session3B_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 3-5 项恢复任务上下文。

**执行任务**：

| 顺序 | 任务 | 工时 | 风险 | 关键文件 |
|------|------|------|------|----------|
| 1 | 4.1 RAG 引擎核心（Chroma + BM25 + RRF） | 30min | 中 | `ai/rag_engine.py` |
| 2 | 4.2 文档处理服务（上传/分块/索引） | 30min | 中 | `ai/document_processor.py` |
| 3 | 4.3 知识库管理 API | 20min | 低 | `api/v1/knowledge_bases.py` |

**验证门禁**：
```bash
python3 -c "
from src.ai.rag_engine import RAGEngine
engine = RAGEngine()
engine.add_document('test.txt', 'Hello world content')
results = engine.search('hello')
print(f'RAG OK: {len(results)} results')
assert len(results) > 0, 'RAG should return results'
"
```

**退出条件**：✅ Chroma+BM25+RRF 混合检索返回结果 + 文档上传/分块/索引正常 + 知识库 API 可用
**标记**：`AUDIT-TRACKER.md` Phase 4 编码完成

---

### Session 3R：Phase 3+4 代码审查（审查，~25min）

**新对话，角色分离**

**审查重点**：
- [x] SSE 协议实现是否正确（6 种事件类型 + event_id + last_event_id）
- [x] API Key 加密存储（cryptography.fernet）是否正确
- [x] RRF 融合算法（k=60）是否正确
- [x] 文档切片策略（512 tokens + 64 overlap）
- [x] 异常路径覆盖（Hermes 不可用时 API 降级行为）

**退出条件**：✅ 无 MUST FIX

---

### Session 4A：Phase 5.1 前端骨架（编码，~1.5h）

> 本 Session 无需后端 API，可用 Mock 先行开发

**Skill 建议**：调用 harness-engineering（3b L2 并行模式 — theme/Layout/routing 三个独立子任务可并行）

**加载文件**：
1. `CONSTITUTION.md`（§8 UI/UX 约束）
2. `specs/v2.0-ui-ux-design.md`（§U01-U05 + 设计令牌）
3. `plans/frontend-implementation-plan.md`（§Stage F5-1）
4. `ui-ux-design.md`（§3 Ant Design 5 主题配置）
5. （生成位置）`spec-driven-dev/contracts/Session4A_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 2-5 项恢复任务上下文。

**执行任务**（三个独立任务可并行）：

| 顺序 | 任务 | 工时 | 风险 | 关键文件 | 并行 |
|------|------|------|------|----------|------|
| 1a | U01 全局主题 | 15min | 低 | `theme/index.ts` + `ai-native-variables.css` | ⚡ 并行 |
| 1b | U02 全局布局 | 20min | 低 | `AppLayout.tsx`, `Sidebar.tsx`, `Header.tsx` | ⚡ 并行 |
| 1c | U03 路由系统 | 15min | 低 | `App.tsx`, `config/routes.ts` | ⚡ 并行 |
| 2 | U04 API 客户端 + SSESessionParser | 20min | 中 | `api/client.ts`, `sse/SSESessionParser.ts` | 串行 |
| 3 | U05 Error Handling | 25min | 中 | `ErrorBoundary.tsx`, 4 层错误边界 | 串行 |

**验证门禁**：
```bash
cd frontend && npm run build
# 预期: 无 TypeScript 报错，构建产物在 dist/
```

**退出条件**：✅ `npm run build` 无 TS 报错 + 路由可导航 + Layout 渲染正确
**截图验证**：Layout 完整渲染（侧边栏 240px + 顶栏 56px + 内容区）；ErrorBoundary 触发后显示 Fallback UI
**标记**：`AUDIT-TRACKER.md` Phase 5.1 完成

---

### Session 4B：Phase 5.2 Agent 管理 UI（编码，~1.5h）

> 使用 Mock API 开发，无需后端就绪

**Skill 建议**：调用 harness-engineering（3b L2 并行模式 — 列表页和表单页可并行）

**加载文件**：
1. `specs/v2.0-ui-ux-design.md`（§U06-U07 + U13 AI-Native 组件）
2. `plans/frontend-implementation-plan.md`（§Stage F5-2）
3. `analysis/frontend-design-supplement.md`
4. `prototype/index.html`（Foundation / Agent 平台视觉参考）
5. （生成位置）`spec-driven-dev/contracts/Session4B_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 1、5 项恢复任务上下文。

**执行任务**（列表页和表单页可并行）：

| 顺序 | 任务 | 工时 | 风险 | 关键文件 |
|------|------|------|------|----------|
| 1a | U06 Agent 列表页 | 35min | 低 | `AgentListPage.tsx`, `AgentTable.tsx`, `AgentStatus.tsx` |
| 1b | U07 Agent 创建/编辑表单 | 45min | 中 | `AgentFormPage.tsx`, 3 步向导, `HermesConfigPanel.tsx` |
| 2 | U13 AI-Native 组件集 | 25min | 中 | `AgentStatus`, `TypingIndicator`, `ConfidenceBanner` 等 8 个 |

**验证门禁**：
```bash
cd frontend && npm run build && npm run dev &
# 手动验证:
# 1. Agent 列表页显示 mock 数据表格
# 2. 创建 Agent 三步向导可交互
# 3. AgentStatus 5 状态脉冲动画正确
```

**退出条件**：✅ 列表页 + 表单页可交互 + AI-Native 组件渲染正确
**截图验证**：Agent 列表页表格行 + 统计条 + 状态彩色圆点标识；三步向导 Step 1 表单 + Step 2 模型配置 Slider/Checkbox 可交互
**标记**：`AUDIT-TRACKER.md` Phase 5.2 完成

---

### Session 4C：Phase 5.3 对话界面 + 知识库 + 设置（编码，~2h）

> SSE 对话界面需要后端 API 就绪，知识库/设置页可用 Mock

**Skill 建议**：调用 harness-engineering（3a 串行模式，SSE 对话为核心高复杂任务）

**加载文件**：
1. `specs/v2.0-ui-ux-design.md`（§U08 SSE 对话 + §U10 知识库 + §U11 设置页）
2. `plans/frontend-implementation-plan.md`（§Stage F5-3 + F5-4）
3. `analysis/frontend-design-supplement.md`（SSE 渲染节流）
4. （生成位置）`spec-driven-dev/contracts/Session4C_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 1、4 项恢复任务上下文。

**执行任务**（SSE 对话优先级最高）：

| 顺序 | 任务 | 工时 | 风险 | 关键文件 |
|------|------|------|------|----------|
| 1 | U08 SSE 对话界面（核心） | 50min | **高** | `AgentChat.tsx`, `ChatPanel.tsx`, `MessageList.tsx`, `MessageBubble.tsx` |
| 2 | U10 知识库管理 | 35min | 中 | `KnowledgeBase.tsx`, `KnowledgeBaseDetail.tsx`, `DocumentUploader.tsx` |
| 3 | U11 设置页 | 20min | 低 | `SettingsPage.tsx`, `ModelProfileList.tsx` |

**验证门禁**：
```bash
cd frontend && npm run build
# 手动验证:
# 1. SSE 对话界面流式展示正常
# 2. 引用来源 hover 卡片
# 3. 置信度提示条显示
# 4. 知识库卡片网格 + 文档上传
# 5. 设置页模型配置表单
```

**退出条件**：✅ `npm run build` 无报错 + 对话界面 SSE 渲染 + 知识库 CRUD + 设置页
**截图验证**：对话界面完整渲染（Header + 消息气泡 + 输入区 + 置信度提示条）；知识库卡片网格 + 设置页模型 Profile 表格
**标记**：`AUDIT-TRACKER.md` Phase 5.3 完成

---

### Session 4R：Phase 5 前端审查（审查，~30min）

**新对话，角色分离**

**审查重点**：
- [x] SSE 消费：SSESessionParser buffer + split('\n\n') 跨 chunk 处理
- [x] SSE 渲染：200ms 节流 + 50 Token 强制渲染
- [x] SSE 取消：AbortController + useEffect cleanup
- [x] SSE 重连：event_id + last_event_id + 3 次指数退避
- [x] 设计系统一致性：色彩/字体/间距/动画令牌
- [x] 组件目录结构是否与 `plans/frontend-implementation-plan.md` 一致
- [x] TypeScript strict 模式无隐式 any

**退出条件**：✅ 无 MUST FIX

---

### Session D：Docker 编排（部署，~1h）

**Skill 建议**：调用 **ai-dev-factory**（Phase 8 Docker 脚本）

**加载文件**：
1. `specs/v2.0-foundation.md`（§F10 Docker Compose）
2. `plans/v2.0-foundation-plan.md`（§Phase 6 文件清单）
3. （生成位置）`spec-driven-dev/contracts/SessionD_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 1-3 项恢复任务上下文。

**执行任务**：

| 顺序 | 任务 | 工时 | 关键文件 |
|------|------|------|----------|
| 1 | Backend Dockerfile | 15min | `backend/Dockerfile` |
| 2 | Frontend Dockerfile + Nginx | 15min | `frontend/Dockerfile`, `nginx.conf` |
| 3 | Docker Compose 编排 | 20min | `docker-compose.yml`, `.env.example` |

**验证门禁**：
```bash
docker compose build && docker compose up -d
curl http://localhost:8000/health
curl http://localhost:3000
docker compose down
```

**退出条件**：✅ `docker compose up -d` 一键启动 + 前后端通信正常 + 优雅关闭 <10s
**标记**：`AUDIT-TRACKER.md` Phase 6 完成

---

### Session INT：集成测试（测试，~1h）

> **v2.0 新增**：这是独立的集成测试 Session，不作为 Docker 阶段的子任务

**Skill 建议**：调用 harness-engineering（阶段 5 测试模式）

**加载文件**：
1. `CONSTITUTION.md`（§4 代码质量约束）
2. `specs/v2.0-foundation.md`（验收标准速览表）
3. `tasks/v2.0-foundation-tasks.md`（所有任务的验收条件）
4. （生成位置）`spec-driven-dev/contracts/SessionINT_CONTRACT.md`

> **Compaction 指引**：如经历上下文压缩，优先重新读取第 3-4 项恢复测试上下文。

**执行测试**：
```bash
# 1. 后端测试
cd backend && pytest --cov=src --cov-report=term-missing

# 2. 前端测试
cd frontend && npx vitest run --coverage

# 3. 宪法合规检查
python3 spec-driven-dev/scripts/check-code-consistency.py \
  --spec spec-driven-dev/specs/v2.0-foundation.md \
  --code-dir ./backend/src

# 4. 端到端 SSE 流式测试
curl -s -N -X POST http://localhost:8000/api/v1/agents/{id}/chat/stream \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"message":"hello"}' | grep -q "event: token" && echo "SSE OK"
```

**测试范围**：
- [x] 后端单元测试覆盖（目标 ≥60%）
- [x] 前端组件测试覆盖
- [x] SSE 流式协议端到端验证
- [x] Auth 鉴权全链路
- [x] CRUD 全链路
- [x] RAG 检索端到端

**退出条件**：✅ 后端测试通过 + 前端测试通过 + 宪法合规检查通过 + SSE 端到端握手成功
**标记**：`AUDIT-TRACKER.md` 集成测试完成

---

## 4. 并行化方案（v2.0）

### 4.1 依赖关系总览

```
Session 0: 环境验证 (15min) ⚡ 无依赖
   ↓
Session 1C: Phase 1 骨架 (~2.5h) ⚡ 串行必须，所有 Phase 的基础
Session 1R: Phase 1 审查 (~20min) ⚡ 依赖 1C
   ↓
┌────────────────────────────────────────────────────────────────────┐
│                     ╔══════════════╩══════════════╗                 │
│                     ║                              ║                 │
│                Session 2C: Hermes            Session 4A: 前端骨架   │
│                Session 2R: 审查              Session 4B: Agent页    │
│                Session 3A: API                (使用 Mock 先行)      │
│                Session 3B: RAG                                       │
│                Session 3R: 审查                                       │
│                     ║                              ║                 │
│                     ╚══════════════╦══════════════╝                 │
│                                Session 4C: 对话+知识库                │
│                                (需要后端 SSE API 就绪)               │
│                                Session 4R: 前端审查                  │
└────────────────────────────────────────────────────────────────────┘
                               ↓
                    Session D: Docker (~1h)
                               ↓
                    Session INT: 集成测试 (~1h)
```

### 4.2 并行执行矩阵

| 时间块 | Session | 内容 | Skill | AI 执行 | 人工 |
|--------|---------|------|-------|---------|------|
| T0 | Session 0 | 环境验证 | — | 15min | 确认 Hermes |
| T0→T1 | Session 1C | Phase 1 编码 | 原生 | ~2h | 验证 Swagger |
| T1 | Session 1R | Phase 1 审查 | 新对话 | 20min | 确认修复 |
| **T1→T3（并行窗口）** | | | | | |
| T1→T2 | Session 2C | Hermes+Pipeline | **harness 3d** | ~2h | — |
| T1→T2 | Session 4A | 前端骨架 | **harness 3b** | ~1h | — |
| T2→T3 | Session 3A | API 层 | **harness 3a** | ~1.5h | — |
| T2→T3 | Session 4B | Agent 页 | **harness 3b** | ~1.5h | — |
| T3 | Session 2R | Hermes审查 | 新对话 | 25min | 确认 |
| T3→T4 | Session 3B | RAG 引擎 | **harness 3a** | ~1.5h | — |
| T3→T4 | Session 4C | 对话+知识库 | **harness 3a** | ~2h | — |
| T4 | Session 3R | API+RAG审查 | 新对话 | 25min | 确认 |
| T4 | Session 4R | 前端审查 | 新对话 | 30min | 确认 |
| T5 | Session D | Docker | **ai-factory** | ~1h | 确认部署 |
| T6 | Session INT | 集成测试 | **harness** | ~1h | 确认全链路 |

### 4.3 并行化收益

| 对比项 | v1.0（串行） | v2.0（并行） | 节省 |
|--------|-------------|-------------|------|
| Session 数 | 6 | 11 | 增加（更细粒度） |
| 总 AI 执行时间 | ~190min | ~220min | 略增（审查时间增加） |
| **墙钟时间（串行）** | **~8h** | **~9h** | 略增 |
| **墙钟时间（并行）** | **~5-6h** | **~4-5h** | **减少 ~1h** |
| 每次 Session 最大任务数 | 7 | 4 | **上下文压力减半** |
| Code Review 轮次 | 1 | 4 | **质量提升 4 倍** |
| 集成测试 | 无 | 独立 Session | **测试可靠性提升** |

---

## 5. 排期估算

### 各 Session 时间明细

| Session | 内容 | 类型 | AI 执行 | 前置依赖 |
|---------|------|------|---------|---------|
| Session 0 | 环境验证 | 验证 | 15min | 无 |
| Session 1C | Phase 1 骨架 | 编码 | ~30min | Session 0 |
| Session 1R | Phase 1 审查 | 审查 | ~20min | Session 1C |
| Session 2C | Hermes + Pipeline | 编码 | ~30min | Session 1C |
| Session 2R | Phase 2 审查 | 审查 | ~25min | Session 2C |
| Session 3A | API 层 | 编码 | ~25min | Session 1C |
| Session 3B | RAG 引擎 | 编码 | ~20min | Session 1C |
| Session 3R | Phase 3+4 审查 | 审查 | ~25min | Session 3A + 3B |
| Session 4A | 前端骨架 | 编码 | ~20min | Session 1C |
| Session 4B | Agent 页 | 编码 | ~25min | Session 4A |
| Session 4C | 对话+知识库 | 编码 | ~25min | Session 4A + 3A |
| Session 4R | 前端审查 | 审查 | ~30min | Session 4B + 4C |
| Session D | Docker | 部署 | ~15min | 全部代码就绪 |
| Session INT | 集成测试 | 测试 | ~30min | Session D |
| **合计** | | | **~5h 10min** | |

### 排期日历

```
Day 0 上午:
  Session 0:  环境验证 (15min)
  Session 1C: Phase 1 编码 (~2h)
  Session 1R: Phase 1 审查 (~20min)

Day 0 下午（并行窗口）:
  后端分支:                    前端分支:
  Session 2C: Hermes (~2h)     Session 4A: 前端骨架 (~1h)
  Session 2R: 审查 (~25min)    Session 4B: Agent页 (~1.5h)

Day 1 上午（并行窗口）:
  Session 3A: API (~1.5h)      Session 4C: 对话+知识库 (~2h)
  Session 3B: RAG (~1.5h)
  Session 3R: 审查 (~25min)    Session 4R: 前端审查 (~30min)

Day 1 下午:
  Session D:   Docker (~1h)
  Session INT: 集成测试 (~1h)
  → 全量修复 + 交付 (~1h)
```

---

## 6. Agentic Engineering Session 工作流增强（v2.1 新增）

> **独立文档**：[plans/agentic-workflow-guide.md](agentic-workflow-guide.md)
> 包含：Session 启动协议、TASK_CONTRACT 机制、StopHook、Compaction 保护、Anti-rot、Research vs Execution 分离。

代理编排、合同管理、Compaction 保护等增强工作流已从本文档拆分到独立指南，避免本文档过于膨胀。

---

## 7. Session 切换协议（v2.0）

### 7.1 Session 间状态传递

```markdown
# spec-driven-dev/blockers.md（自动创建，不存在时跳过）
继承的阻塞/未解决问题:
- [ ] (无)

本 Session 计划:
  类型: [编码/审查/集成/部署]
  目标: [一句话描述]
  任务: [引用 tasks.md 编号]

完成标记:
  AUDIT-TRACKER.md → Phase X [编码完成/审查通过]
  阻塞问题: [如有，写入 blockers.md]
```

### 7.2 各 Session 加载文件清单

| Session | 必须加载 | 可选加载 | 禁止加载 |
|---------|---------|---------|---------|
| 1C | CONSTITUTION + foundation-spec + foundation-plan + tasks(Phase1) | — | ui-ux-design(与后端无关) |
| 2C | CONSTITUTION + foundation-spec + foundation-plan + tasks(Phase2) + architecture-design(§3-4) | — | tasks(Phase3+) |
| 3A | CONSTITUTION + foundation-spec + foundation-plan + tasks(Phase3) + architecture-design(§6) | — | 前端文档 |
| 3B | CONSTITUTION + foundation-spec + foundation-plan + tasks(Phase4) + architecture-design(§4.4) | — | 前端文档 |
| 4A | CONSTITUTION + ui-ux-spec + frontend-plan(Stage1) + ui-ux-design(§3) | prototype/index.html（Foundation 视觉参考） | 后端文档 |
| 4B | ui-ux-spec(§U06-U07) + frontend-plan(Stage2) + frontend-supplement | prototype/index.html（Agent 平台视觉参考） | 后端文档 |
| 4C | ui-ux-spec(§U08-U11) + frontend-plan(Stage3-4) + frontend-supplement | — | 后端文档 |
| D | foundation-spec(§F10) + foundation-plan(§Phase6) | — | 前端文档 |
| INT | CONSTITUTION(§4) + foundation-spec(验收标准) + tasks(全部) | — | — |

---

## 8. 质量门禁体系（v2.0 增强版）

### 8.1 原子任务级门禁

每个任务的验收条件在 `tasks/v2.0-foundation-tasks.md` 中定义。编码 Session 中**每个任务完成后必须验证**才能进入下一个。

### 8.2 Phase 级门禁

每个 Phase 编码 Session 结束时执行：
```bash
# 编译检查
cd backend && python3 -c "import src; print('Backend OK')"
cd frontend && npm run build -- --logLevel error

# 无 TODO/FIXME
! grep -r "TODO\|FIXME" backend/src frontend/src --include="*.py" --include="*.ts" --include="*.tsx"

# 规范检查
python3 -c "
# 检查 print() 语句
import ast, sys, os
for root, _, files in os.walk('backend/src'):
    for f in files:
        if f.endswith('.py'):
            with open(os.path.join(root, f)) as fh:
                for i, line in enumerate(fh, 1):
                    if 'print(' in line and 'print(' not in line.split('#')[0]:
                        print(f'WARN: {f}:{i} has print()')
"
```

### 8.3 Review Session 门禁

```bash
# 审查结论门禁
MUST_FIX_COUNT=$(grep -c "MUST FIX" review/review_v1.md 2>/dev/null || echo 0)
if [ "$MUST_FIX_COUNT" -gt 0 ]; then exit 1; fi
```

### 8.4 集成测试门禁

```bash
# 覆盖率
cd backend && pytest --cov=src --cov-fail-under=60

# 宪法合规（脚本需事先实现）
python3 spec-driven-dev/scripts/check-code-consistency.py \
  --spec spec-driven-dev/specs/v2.0-foundation.md --code-dir backend/src
```

---

## 9. 风险与应对（v2.0 增强版）

| 风险 | 概率 | 影响 | v2.0 应对 |
|------|------|------|----------|
| Hermes API 不一致 | 低 | 高 | **已通过 ADR-007 解决**：源码 vendor 到 `.hermes/` + 启动时契约校验 + 适配器隔离。升级 Hermes = git diff，不会静默发生。Mock 降级仅用于开发调试，生产环境 100% Hermes 能力 |
| AI 上下文超长 | 中 | 中 | **每个 Session ≤6 个文件** + 禁止加载无关文档 + Session 4 拆分为 3 个子 Session |
| 角色未分离（自编码自审） | 高 | 中 | **独立 Review Session（1R/2R/3R/4R）** + 必须关掉编码对话再开审查对话 |
| 单 Session 任务未完成 | 中 | 低 | 更新 `tasks.md` 标记完成部分，剩余任务拆到新 Session |
| SSE 前端实现复杂 | 低 | 中 | SSESessionParser 独立实现 + 先基本流式再 UI 优化 + 200ms 节流防卡顿 |
| Chroma + BM25 依赖冲突 | 低 | 中 | Session 0 验证 chromadb 可导入 + `rank_bm25` 回退 SQLite FTS5 |
| 前后端联调阻塞 | 中 | 中 | 前端 90% 用 Mock 先行 + SSE 对话放在后端 API 就绪后执行 |
| 集成测试发现大量问题 | 中 | 中 | Session INT 后预留修复时间，最多 2 轮修复 |
| AstrBot AGPL-3.0 合规风险 | 低 | 中 | ADR-008：仅参考设计模式（概念层），所有接口/实现已显著差异化；采纳跟踪记录在 `archive/astrbot-analysis.md` §13 |

---

## 10. AstrBot 能力采纳计划

> 已采纳到 Sprint 1 的能力（AgentRunner、AgentStatus、RunnerHooks、RunnerEvent、@register_stage）已在 §3 Sessions 2C/2R 中覆盖。
> 以下为待采纳到未来 Sprint 的能力映射：

| AstrBot 能力 | Sprint | 说明 | 对应 Spec |
|-------------|--------|------|-----------|
| **Provider 回退链** | Sprint 2 | Agent 配置中新增 `provider_fallbacks` 字段，支持主 Provider 不可用时的自动回退 + 指数退避重试 | 新增 `specs/v2.1-provider-failover.md` |
| **上下文预算管理** | Sprint 2 | 新增 `ContextCompressor` 服务，3 级压缩Pipeline（截断 → LLM 摘要 → 减半），保护上下文窗口 | 新增 `specs/v2.1-context-budget.md` |
| **16 种事件类型扩展** | Sprint 2-3 | RunnerEvent.type 从 5 种扩展到 16 种，新增 platform_specific/state_change 等分类 | 更新 `architecture-design.md` §4.2 |
| **插件系统 (__init_subclass__)** | Sprint 3 | 参考 AstrBot 的 Star 插件机制，设计平台插件注册系统 | 新增 `specs/v3.0-plugin-system.md` |
| **插件热重载 (watchfiles)** | Sprint 3 | 开发模式下的插件热加载，基于已引入的 watchfiles 依赖 | 同上 |

> **进度跟踪**：每次 Sprint 启动时，从 `archive/astrbot-analysis.md` §13 加载采纳状态，更新本表。

---

## 11. 推荐执行顺序（速查表）

| 优先级 | Session | 耗时 | Skill | 退出条件 |
|--------|---------|------|-------|---------|
| **P0-0** | Session 0 | 15min | — | Hermes 可导入 |
| **P0-1** | Session 1C | ~2h | 原生 | Swagger + Auth 401 + Schema |
| **P0-2** | Session 1R | 20min | 新对话 | 无 MUST FIX |
| **P0-3** | Session 2C | ~2h | **harness 3d** | Pipeline + Orchestrator |
| **P0-4** | Session 2R | 25min | 新对话 | 无 MUST FIX |
| **P0-5** | Session 3A | ~1.5h | **harness 3a** | CRUD + SSE |
| **P0-6** | Session 3B | ~1.5h | **harness 3a** | RAG 检索 |
| **P0-7** | Session 3R | 25min | 新对话 | 无 MUST FIX |
| **P1-1** | Session 4A | ~1h | **harness 3b** | build 无报错 |
| **P1-2** | Session 4B | ~1.5h | **harness 3b** | 列表+表单 |
| **P1-3** | Session 4C | ~2h | **harness 3a** | SSE 对话+知识库 |
| **P1-4** | Session 4R | 30min | 新对话 | 无 MUST FIX |
| **P1-5** | Session D | ~1h | **ai-factory** | docker compose up |
| **P0-8** | Session INT | ~1h | **harness** | 测试通过+宪法合规 |

---

## 12. 企服服务协同 AI SaaS 后续执行建议

> 以下为当前项目收敛后的下一条业务线，不替代 Sprint 1，而是建立在 Sprint 1 完成之后的产品化方向。v2.1 财税方向保留为历史演进记录，当前主线为 v2.2 企服方向。

### 推荐启动顺序

1. `specs/v2.2-business-service-ai-saas.md` 审核确认
2. `plans/v2.2-business-service-ai-saas-plan.md` 冻结范围
3. `tasks/v2.2-business-service-ai-saas-tasks.md` 进入执行队列
4. 前端视觉参考使用 `prototype/business-service-workbench-v2.2.html`
5. 先做客户企业、服务目录和服务工单，再做材料中心和 AI 预审
6. 最后补客户门户、报告、提醒和商业化计费扩展点

### 推荐优先级

| 优先级 | 内容 | 原因 |
|--------|------|------|
| P0 | CustomerCompany / Contact / ServiceCatalog | 先建立客户和服务边界 |
| P0 | ServiceOrder / ServiceTask / MaterialRequirement | 最快形成可收费交付闭环 |
| P0 | MaterialSubmission / ChecklistReview | 最直接降低材料沟通成本 |
| P1 | KnowledgeAssistant / ClientPortal | 同时服务内部提效和外部体验 |
| P1 | Report / Reminder / Billing Extension | 支撑续费、交付证明和商业化 |

---

## 附录：变更记录

| 日期 | 版本 | 变更内容 |
|------|------|---------|
| 2026-05-21 | v1.0 | 初始版本 |
| 2026-05-21 | **v2.0** | **优化版**：角色分离（4 个独立 Review Session）+ Session 3/4 拆分（7→11 Session）+ Hermes 优先 + 集成测试独立 + 上下文预算控制 + ai-dev-factory/harness-engineering 集成指引 + blockers.md 传递 + 验证命令增强 |
| 2026-05-23 | **v2.2** | 补充企服服务协同 AI SaaS 主线：v2.2 Spec / Plan / Tasks 纳入后续执行队列，v2.1 财税方向保留为历史演进记录 |
