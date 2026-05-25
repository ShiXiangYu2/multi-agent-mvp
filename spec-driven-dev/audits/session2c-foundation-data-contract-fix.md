# 修复记录：Session2C Foundation Data Contract Fix

> 日期：2026-05-23
> 关联合同：`contracts/Session2C_FIX_FOUNDATION_DATA_CONTRACT.md`
> 关联审计：`audits/session2c-foundation-models-schemas-audit.md`

## 修复范围

- B01：Foundation ORM / Schema 主键类型对齐为字符串 UUID。
- B02：Agent 数据契约对齐 `system_prompt`、`knowledge_base_ids`、`hermes_config` 和 `created|idle|active|error` 状态。
- B03：ModelProfile / ToolsetProfile 对齐 `model`、`parameters`、`disabled_toolsets`、`guardrails_config`。
- B04：进程环境变量 Token 场景下，`reset-token` 返回明确 `VALIDATION_ERROR`，避免声称旧 Token 已失效。
- Runtime summary 不再暴露本地 `.hermes` 绝对路径。

## 验证

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 16 passed

PYTHONPATH=backend backend/.venv/bin/python -c "from src.models import Agent; from src.schemas import AgentCreate; print(AgentCreate(name='test', role_description='helper').model_dump())"
# 输出包含 status='created'、knowledge_base_ids=[]、hermes_config=None

cd frontend && npm run build
# build passed

./scripts/stophook.sh --full
# StopHook 全部通过
```

## 结论

开发修复已完成，阻断项已移入 `blockers.md` 已解决区。仍建议开启独立复审后，再进入 Agent CRUD / API 开发。
