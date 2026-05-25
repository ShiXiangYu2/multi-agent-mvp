# TASK_CONTRACT: Session3C_FIX_MODEL_PROFILE_ENCRYPTION

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Audit: `audits/session3c-agent-settings-crud-audit.md`
> 关联 Blocker: B08
> 生成时间：2026-05-23

---

## 1. 目标

修复 ModelProfile API Key 未加密存储问题，使用 Fernet 对称加密保存 API Key，并补充测试证明数据库不保存明文。

## 2. 完成条件

### 2.1 功能验收

- [x] 新增 API Key 加密工具，使用 `cryptography.fernet`。
- [x] ModelProfile create/update 保存密文，不保存原始 `api_key`。
- [x] 无 API 响应返回原始 `api_key`。
- [x] 缺少加密密钥时使用可持久/可配置的安全默认，测试环境可稳定运行。

### 2.2 测试门禁

- [x] 后端测试全部通过。
- [x] 测试覆盖 create/update 后数据库中的 `encrypted_api_key != 原始 api_key`。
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
