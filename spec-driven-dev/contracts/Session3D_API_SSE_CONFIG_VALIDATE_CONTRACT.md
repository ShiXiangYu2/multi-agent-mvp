# TASK_CONTRACT: Session3D_API_SSE_CONFIG_VALIDATE

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` → 任务 3.4、3.5
> 生成时间：2026-05-23

---

## 1. 目标

完成 API 层剩余的 Agent 配置验证端点和最小可用 SSE 流式对话端点。

## 2. 完成条件

### 2.1 功能验收

- [x] `POST /api/v1/agents/{id}/validate-config` 返回 `valid/errors/warnings`，能拒绝未知 Hermes 配置字段。
- [x] validate-config 对不存在的 Agent 返回统一 `AGENT_NOT_FOUND` 错误。
- [x] `POST /api/v1/agents/{id}/chat/stream` 返回 `text/event-stream`。
- [x] SSE 响应包含 `token`、`source_citation`、`done` 事件，且每条消息包含 `id` 和 JSON `data`。
- [x] SSE 端点使用 POST，并通过 `fetch + ReadableStream` 兼容的标准事件流格式。

### 2.2 测试门禁

- [x] 后端测试全部通过。
- [x] 至少 4 条测试覆盖 validate-config 合法/非法、SSE 格式、SSE 事件类型。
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
