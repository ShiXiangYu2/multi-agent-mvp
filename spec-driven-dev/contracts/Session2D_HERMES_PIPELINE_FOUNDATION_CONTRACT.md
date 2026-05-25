# TASK_CONTRACT: Session2D_HERMES_PIPELINE_FOUNDATION

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` → 任务 2.1、2.2、2.3、2.4、2.5
> 生成时间：2026-05-23

---

## 1. 目标

补齐 Hermes Runtime Orchestrator、AgentPool、EventBus、PipelineScheduler 和 9 个 Pipeline Stage 骨架，为后续 RAG 与真实 SSE 执行链路打底。

## 2. 完成条件

### 2.1 功能验收

- [x] `AgentPool.get_or_create()` 可按 `agent_id + conversation_id` 创建/复用 Runner，并支持回收。
- [x] `HermesRuntimeOrchestrator.get_or_create_agent()` 返回可用 Runner，`recycle_agent()` 可释放实例。
- [x] Agent + ModelProfile + ToolsetProfile 能映射为 Hermes runner config，HermesConfig 未知字段抛 `VALIDATION_ERROR`。
- [x] `EventBus.publish()` 和 `dispatch_once()` 可按顺序消费并路由到 PipelineScheduler。
- [x] `PipelineScheduler` 按 3-Phase 顺序执行 Pre(1-4) → AgentExecute(5) → Post(6-9)，支持 Stage 超时与 `stop_propagation()` 短路。
- [x] 9 个 Stage 文件可导入并可通过 Scheduler 执行。

### 2.2 测试门禁

- [x] 后端测试全部通过。
- [x] 至少 8 条测试覆盖 AgentPool、Orchestrator、EventBus、Pipeline 顺序/超时/短路、Stage 导入。
- [x] StopHook `--full` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`
- `.hermes/`
- `.AstrBot-master/`
- `.teamclaw-main/`

## 3. 验证命令

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
./scripts/stophook.sh --full
```

## 4. 合同确认

```text
Agent 签名: Codex
日期: 2026-05-23
```
