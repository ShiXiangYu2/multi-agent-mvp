# TASK_CONTRACT: Session 2C Foundation Models, Schemas, and Token Reset

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` → 任务 1.3、1.4，并修复综合合规审查 6.1/6.2。
> 生成时间：2026-05-23

---

## 1. 目标

补齐 Foundation Phase 1 的核心 ORM 模型和 Pydantic Schema，并修复平台 Token 持久化与重置 API，解除继续进入 Agent CRUD / Pipeline Session 前的基础缺口。

## 2. 完成条件

### 2.1 功能验收

- [x] 8+ 个 Foundation ORM 模型可导入，包含 Agent、ModelProfile、ToolsetProfile、ChannelBinding、KnowledgeBase、Document、AuditLog、Workflow/WorkflowNode。
- [x] `Base.metadata.create_all()` 能创建 Foundation 核心表，至少覆盖模型关系映射。
- [x] Agent / ModelProfile / ToolsetProfile / KnowledgeBase / Chat Pydantic Schema 可导入并完成基础字段校验。
- [x] `AgentCreate(name="test", role_description="helper").model_dump()` 输出默认 runner/status 等字段。
- [x] 平台 API Token 首次生成后持久化到 `.env`，并支持 `POST /api/v1/settings/reset-token` 重置旧 Token。

### 2.2 测试门禁

- [x] 后端至少 12 条测试全部通过。
- [x] `PYTHONPATH=backend backend/.venv/bin/python -c "from src.models import Agent; from src.schemas import AgentCreate"` 无报错。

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
PYTHONPATH=backend backend/.venv/bin/python -c "from src.models import Agent; from src.schemas import AgentCreate; print(AgentCreate(name='test', role_description='helper').model_dump())"
cd frontend && npm run build
./scripts/stophook.sh --full
```

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```text
Agent 签名: Codex
日期: 2026-05-23
```
