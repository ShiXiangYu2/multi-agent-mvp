# 开发记录：Session3D API SSE + Config Validate

> 日期：2026-05-23
> 关联合同：`contracts/Session3D_API_SSE_CONFIG_VALIDATE_CONTRACT.md`
> 关联任务：`tasks/v2.0-foundation-tasks.md` → 任务 3.4、3.5

## 实现范围

- 新增 `backend/src/schemas/hermes_config.py`：
  - `HermesConfig` 使用 `extra="forbid"` 拒绝未知 L3 Hermes 配置字段。
  - `ConfigValidationResponse` 返回 `valid/errors/warnings/config`。
- 扩展 `backend/src/api/v1/agents.py`：
  - `POST /api/v1/agents/{id}/validate-config` 校验已保存的 `agent.hermes_config`。
  - 不存在的 Agent 复用统一 `AGENT_NOT_FOUND` 错误。
- 新增 `backend/src/api/v1/chat.py`：
  - `POST /api/v1/agents/{id}/chat/stream` 返回 `text/event-stream`。
  - MVP 阶段输出确定性 `token/source_citation/done` 事件，每条事件含 `id` 和 JSON `data`。
  - 当前仓库尚无 Pipeline 实现，本端点先提供协议可用的最小流式响应，后续 Pipeline Session 替换执行源。
- 新增 `backend/tests/test_api_sse_config_validate.py` 覆盖本阶段接口。

## 验证

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_api_sse_config_validate.py -q
# 5 passed

PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 37 passed

./scripts/stophook.sh --full
# Backend import OK
# Frontend build OK
# Quality gate OK
# Backend tests: 37 passed
# Contract completed
```

## 结论

Session3D 开发完成，建议开启独立 code-audit 复审后，再将 `API 层（SSE + Config Validate）` 标记为通过。
