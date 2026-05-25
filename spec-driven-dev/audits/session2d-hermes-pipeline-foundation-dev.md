# 开发记录：Session2D Hermes Pipeline Foundation

> 日期：2026-05-23
> 关联合同：`contracts/Session2D_HERMES_PIPELINE_FOUNDATION_CONTRACT.md`
> 关联任务：`tasks/v2.0-foundation-tasks.md` → 任务 2.1、2.2、2.3、2.4、2.5

## 实现范围

- 新增 `backend/src/ai/agent_pool.py`：
  - 以 `agent_id + conversation_id` 隔离 Runner 实例。
  - 支持复用、回收、闲置清理和 LRU 容量淘汰。
- 新增 `backend/src/services/orchestrator.py`：
  - 从 Agent、ModelProfile、ToolsetProfile 构建 runner config。
  - 通过 `HermesConfig` 校验 L3 配置，未知字段抛 `VALIDATION_ERROR`。
  - 解密 ModelProfile API Key 后仅注入运行时配置。
- 新增 `backend/src/pipeline/`：
  - `PipelineEvent`、`PipelineStage`、`register_stage`、`PipelineScheduler`、`EventBus`。
  - Scheduler 按 Pre → Agent → Post 三阶段执行，支持超时和短路。
  - 9 个默认 Stage 骨架以及 `AuditBatchWriter`。
- 新增 `backend/tests/test_hermes_pipeline_foundation.py`，覆盖池化、映射、事件消费、调度行为和默认 Stage 全链路。

## 范围说明

- `RAGRetrievalStage` 当前只保留接口和空结果占位，真实 Chroma/BM25/RRF 检索属于后续 RAG Session。
- `AgentExecuteStage` 在没有注入 Orchestrator 时输出确定性响应，便于底座测试；真实 Hermes 执行路径通过注入 Orchestrator 使用已有 Runner adapter。

## 验证

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_hermes_pipeline_foundation.py -q
# 10 passed

PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 47 passed

./scripts/stophook.sh --full
# Backend import OK
# Frontend build OK
# Quality gate OK
# Backend tests: 47 passed
# Contract completed
```

## 结论

Session2D 开发完成。仍需独立 code-audit 复审后，才能将 `Hermes 运行时 + Pipeline/EventBus` 标记为通过并进入 RAG 阶段。
