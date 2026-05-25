# 审计报告：Session2D Hermes Runtime + Pipeline/EventBus Foundation

> 审计日期：2026-05-24 | 审计范围：backend
> 关联任务：`tasks/v2.0-foundation-tasks.md` → 任务 2.1、2.2、2.3、2.4、2.5
> 关联合同：`contracts/Session2D_HERMES_PIPELINE_FOUNDATION_CONTRACT.md`
> 关联宪法：`CONSTITUTION.md` v2.3
> 代码版本：未提交工作树，无可用 HEAD commit

---

## 审计信息

| 项目 | 内容 |
|------|------|
| 审计类型 | 独立 code-audit 复审 |
| 审计范围 | HermesRuntimeOrchestrator、AgentPool、Pipeline/EventBus、9 个 Stage、Session2D 测试与开发记录 |
| 审计路径 | `backend/src/ai/agent_pool.py`, `backend/src/services/orchestrator.py`, `backend/src/pipeline/**`, `backend/tests/test_hermes_pipeline_foundation.py` |
| 依据文件 | `CONSTITUTION.md`, `specs/v2.0-foundation.md`, `tasks/v2.0-foundation-tasks.md`, `design/architecture-design.md`, `blockers.md` |
| 非审计范围 | 不修改实现代码、`blockers.md`、`AUDIT-TRACKER.md`；不审计 RAG 真实检索、真实 SSE API、Runner adapter 深层实现 |

---

## 审计结论

| 审计项 | 结果 | 说明 |
|--------|------|------|
| 宪法合规 | ✅ | 本范围内满足已标记的 Pipeline 3-Phase、EventBus asyncio.Queue、Pydantic 验证、API Key 运行时解密注入要求 |
| Spec/Task 一致 | ⚠️ | Session2D 合同范围满足；EventBus、异常处理、审计写入距离架构设计完整态仍有差距 |
| 代码质量 | ⚠️ | 阻断 0；警告 4；建议 3 |
| 安全检查 | ✅ | 未发现 API key 明文持久化或响应泄露；Orchestrator 仅在 runner config 中注入解密值 |
| 测试验证 | ✅ | 范围测试、后端全量测试、StopHook 均通过 |
| **整体结论** | **通过** | 可视为 Session2D foundation 底座通过；警告项应在 EventBus/Pipeline 生产化或 RAG/SSE 接入前补齐 |

---

## 发现汇总

### 🔴 必须修复（0 项）

未发现阻断级 bug、安全泄露、合同完成条件误判或 Non-Goals 违规。

### 🟡 建议修复（4 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/pipeline/event_bus.py:14` | EventBus 当前只持有单个 `scheduler`，`dispatch_once()` 直接转发；架构设计要求 `event.target_agent_id -> PipelineScheduler` 映射、长期 `dispatch()` 循环、队列容量/超时/DLQ/背压。当前实现满足 Session2D 合同的 `dispatch_once` 底座，但不能被描述为完整 EventBus 架构。 | 后续补 `register_scheduler(agent_id, scheduler)`、`dispatch()` 循环、bounded queue、publish timeout 和 DLQ；或在计划中继续明确这是 foundation-only 缩小版。 |
| 2 | `backend/src/pipeline/scheduler.py:31` | Scheduler 只捕获 Stage 超时，普通 Stage 异常会向外冒泡并中止后续 Post stages，可能绕过 `AuditLogStage` 与 `RespondStage`。当前默认 Stage 不触发该问题，但真实 RAG/Hermes/过滤器接入后风险会上升。 | 在 `_run_stage()` 捕获非超时异常并记录到 `event.metadata["stage_errors"]`；对 `AgentExecuteStage` 可保留可配置的错误传播策略。 |
| 3 | `backend/src/ai/agent_pool.py:127` | `recycle()` / LRU 淘汰只是从 `_pool` 移除 runner，没有显式调用 runner cleanup/close。任务 2.1 写的是“释放资源”，当前依赖 Python GC，真实 Hermes 会话或外部连接接入后可能释放不及时。 | 给 `AgentRunner` 增加可选 `cleanup()` / `close()` 协议，`_evict()` 中显式 await；补回收时资源释放测试。 |
| 4 | `backend/src/pipeline/stages/audit_batch_writer.py:9` | `AuditBatchWriter` 当前是内存队列，`AuditLogStage` 只 enqueue payload，没有 SQLite 批量持久化。开发记录把 9 个 Stage 定位为骨架，此处不阻断；但任务 2.5 对 `audit_log.py` 的“完成版：异步写入”描述比实现更强。 | 在进入真实 Agent 调用链路前补 SQLite 批量写入，或把任务/合同措辞改为“内存队列占位”。 |

### 🔵 改进建议（3 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/tests/test_hermes_pipeline_foundation.py` | 已覆盖复用、全局容量、顺序、短路、超时和默认链路；缺少“同一 agent 不同 conversation 隔离”和“每 agent 并发上限淘汰”的直接断言。 | 增加两个 AgentPool 单测，避免后续改动破坏隔离键策略。 |
| 2 | `backend/tests/test_hermes_pipeline_foundation.py` | 未覆盖 Scheduler 普通异常和 EventBus 无 scheduler / 多 scheduler 场景。 | 在补 EventBus mapping 和异常策略时同步补失败路径测试。 |
| 3 | `spec-driven-dev/audits/session2d-hermes-pipeline-foundation-dev.md` | RAG placeholder 记录清晰；AgentExecute fallback、AuditLog 内存队列、Respond 仅构造 response events 的占位边界还可以更明确。 | 后续开发记录中把“可执行骨架”和“生产完成版”逐项拆开，降低审计歧义。 |

---

## 重点验证

### 1. AgentPool 隔离、复用、回收、容量

- ✅ `PoolKey(agent_id, conversation_id)` 明确使用双键隔离，见 `backend/src/ai/agent_pool.py:14`。
- ✅ `get_or_create()` 命中同一 key 时复用 runner 并移动 LRU 位置，见 `backend/src/ai/agent_pool.py:67`。
- ✅ 新 conversation 创建独立 runner，容量检查在创建前执行，见 `backend/src/ai/agent_pool.py:75`。
- ✅ `recycle(agent_id, conversation_id)` 支持单会话回收，`conversation_id=None` 时回收该 Agent 所有会话，见 `backend/src/ai/agent_pool.py:87`。
- ⚠️ 显式资源释放缺失，详见警告 3。

### 2. Orchestrator 配置映射与 API key

- ✅ `HermesConfig.model_validate(agent.hermes_config or {})` 使用 `extra="forbid"` schema，未知字段会转换为 `PlatformException(VALIDATION_ERROR)`，见 `backend/src/services/orchestrator.py:56`。
- ✅ Agent L1 字段、ModelProfile L2 字段、ToolsetProfile guardrails 字段均进入 runner config，见 `backend/src/services/orchestrator.py:66`。
- ✅ `encrypted_api_key` 仅经 `decrypt_secret()` 解密后注入运行时 config，未写回数据库、未出现在 API response 路径中，见 `backend/src/services/orchestrator.py:87`。
- ✅ 测试验证 runner context 中为解密后的 `api_key`，且未知 HermesConfig 抛 `VALIDATION_ERROR`，见 `backend/tests/test_hermes_pipeline_foundation.py:166` 与 `:209`。

### 3. EventBus / Scheduler

- ✅ `EventBus` 使用 `asyncio.Queue`，`publish()` 入队，`dispatch_once()` / `drain()` 按 FIFO 消费，见 `backend/src/pipeline/event_bus.py:16`。
- ✅ `PipelineScheduler` 按 `StagePhase.PRE -> AGENT -> POST` 执行，并按 `(phase, order)` 排序，见 `backend/src/pipeline/scheduler.py:14` 与 `:19`。
- ✅ `asyncio.wait_for()` 支持 per-stage timeout，超时记录到 `event.metadata["timeouts"]` 后继续，见 `backend/src/pipeline/scheduler.py:31`。
- ✅ `stop_propagation()` 会终止后续 Stage，见 `backend/src/pipeline/stage.py:37` 和 `backend/src/pipeline/scheduler.py:22`。
- ⚠️ EventBus 当前是 foundation-only 缩小版，缺少架构设计中的 scheduler mapping、长期 dispatch loop、背压和 DLQ，详见警告 1。

### 4. 9 个 Stage 导入与执行

- ✅ `DEFAULT_STAGES` 包含 9 个默认 Stage，顺序为 RateLimit → InputFilter → IntentRouter → RAGRetrieval → AgentExecute → OutputFilter → CitationInject → AuditLog → Respond，见 `backend/src/pipeline/stages/__init__.py:16`。
- ✅ 默认链路可执行，测试覆盖 `test_default_pipeline_executes_end_to_end`。
- ✅ `RAGRetrievalStage` 当前明确为空结果占位，开发记录也说明真实 Chroma/BM25/RRF 属于后续 RAG Session。
- ✅ `AgentExecuteStage` 无 Orchestrator 时提供确定性响应，注入 Orchestrator 时调用 pooled runner，见 `backend/src/pipeline/stages/agent_execute.py:24`。
- ⚠️ `AuditLogStage` 与 `RespondStage` 仍偏占位，不能等同于生产级审计持久化和真实 SSE 发送控制，详见警告 4。

---

## 验证结果

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_hermes_pipeline_foundation.py -q
# 10 passed in 2.75s

PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 47 passed in 6.01s

./scripts/stophook.sh --full
# Backend 编译通过
# Frontend 构建通过
# 质量门禁通过
# Backend tests: 47 passed
# 合同所有项目已标记完成
# StopHook 全部通过
```

---

## 最终意见

Session2D 作为 Foundation 底座可以通过：AgentPool 双键隔离、Orchestrator 配置映射、API key 运行时解密、3-Phase Scheduler、Stage 导入和默认链路执行均成立。

进入后续 RAG、真实 Hermes/SSE 或生产化 Pipeline 前，应优先处理 EventBus 完整路由/背压、Scheduler 普通异常隔离、AgentPool 显式资源释放、AuditLog 持久化这四类警告。
