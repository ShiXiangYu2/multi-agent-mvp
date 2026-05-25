# TASK_CONTRACT: Session2C_FIX_FOUNDATION_REMAINING_MODELS

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Review: `audits/session2c-foundation-data-contract-fix-review.md`
> 关联 Blockers: B05、B06、B07
> 生成时间：2026-05-23

---

## 1. 目标

补齐 Foundation 剩余数据模型契约，使 ChannelBinding、Document、AuditLog 与 `v2.0-foundation.md` §6 对齐。

## 2. 完成条件

### 2.1 功能验收

- [x] ChannelBinding 使用 `routing_strategy` 默认 `fixed`，字段名使用 `config`。
- [x] Document 使用 `file_path`，Schema 同步移除 `storage_path` 契约。
- [x] AuditLog 使用 `type`、`actor`、`action`、`input_data`、`output_data`、`metadata` 契约。
- [x] 对应测试覆盖 ChannelBinding / Document / AuditLog 与 Spec 字段一致性。

### 2.2 测试门禁

- [x] 后端测试全部通过。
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
