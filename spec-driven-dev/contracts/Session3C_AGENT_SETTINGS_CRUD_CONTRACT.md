# TASK_CONTRACT: Session3C_AGENT_SETTINGS_CRUD

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` → 任务 3.1、3.2、3.3
> 生成时间：2026-05-23

---

## 1. 目标

实现 Foundation Phase 3 的 Agent CRUD、ModelProfile CRUD + 测试连接、ToolsetProfile CRUD，为后续 HermesConfig validate 和 SSE 对话 API 打基础。

## 2. 完成条件

### 2.1 功能验收

- [x] `POST /api/v1/agents`、`GET /api/v1/agents`、`GET /api/v1/agents/{id}`、`PUT /api/v1/agents/{id}`、`DELETE /api/v1/agents/{id}` 可用。
- [x] Agent CRUD 使用 service 层封装数据库访问，API handler 不直接写业务逻辑。
- [x] `POST/GET/PUT/DELETE /api/v1/settings/model-profiles` 可用。
- [x] `POST /api/v1/settings/model-profiles/{id}/test` 返回 ok/error 结构。
- [x] `POST/GET/PUT/DELETE /api/v1/settings/toolset-profiles` 可用。
- [x] 404 使用统一错误格式。

### 2.2 测试门禁

- [x] 后端至少 28 条测试全部通过，包含 Agent CRUD、ModelProfile CRUD/测试连接、ToolsetProfile CRUD 和 404。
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
