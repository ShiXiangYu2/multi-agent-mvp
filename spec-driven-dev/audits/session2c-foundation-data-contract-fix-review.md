# 复审报告：Session2C Foundation Data Contract Fix

> 日期：2026-05-23
> 复审范围：`Session2C_FIX_FOUNDATION_DATA_CONTRACT`
> 关联 Spec：`spec-driven-dev/specs/v2.0-foundation.md` §6

## 结论

**B01-B04 已修复，但“项目骨架与数据模型”整体仍不能标记通过。**

## 已确认修复

| Blocker | 复审结论 | 说明 |
|---------|----------|------|
| B01 UUID 主键 | ✅ 已修复 | Agent / ModelProfile / ToolsetProfile 等核心表已改为 `String(36)` UUID。 |
| B02 Agent 契约 | ✅ 已修复 | 已包含 `system_prompt`、`knowledge_base_ids`、`hermes_config`，状态默认 `created`。 |
| B03 ModelProfile / ToolsetProfile 契约 | ✅ 已修复 | 已包含 `model`、`parameters`、`disabled_toolsets`、`guardrails_config`。 |
| B04 env-token reset | ✅ 已修复 | 进程环境变量 Token 场景返回 `VALIDATION_ERROR`，不声称旧 Token 已失效。 |

## 新发现阻断项

| ID | 文件 | 问题 |
|----|------|------|
| B05 | `backend/src/models/channel_binding.py` | `routing_strategy` 默认值为 `fixed_binding`，Spec 要求 `fixed|intent|mention`；字段名为 `channel_config`，Spec 要求 `config`。 |
| B06 | `backend/src/models/document.py`、`backend/src/schemas/knowledge_base.py` | 当前使用 `storage_path`，Spec 要求 `file_path`。 |
| B07 | `backend/src/models/audit_log.py` | 当前字段为 `event_type/input_summary/output_summary`，Spec 要求 `type/actor/action/input_data/output_data/metadata`。 |

## 验证

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 16 passed

./scripts/stophook.sh --full
# StopHook passed
```

## 建议

开一个小补修 Session：`Session2C_FIX_FOUNDATION_REMAINING_MODELS`，只对齐 ChannelBinding / Document / AuditLog 及对应 Schema/测试。完成后再复审，通过后进入 Agent CRUD/API。
