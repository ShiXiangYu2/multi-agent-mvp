# TASK_CONTRACT: Session2C_FIX_FOUNDATION_DATA_CONTRACT

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Audit: `audits/session2c-foundation-models-schemas-audit.md`
> 关联 Blockers: B01、B02、B03、B04
> 生成时间：2026-05-23

---

## 1. 目标

修复 Session2C 审计阻断项，使 Foundation ORM / Schema 数据契约与 `v2.0-foundation.md` §6 对齐，并保证 Token reset 在环境变量 Token 场景下不会误报“旧 Token 已立即失效”。

## 2. 完成条件

### 2.1 功能验收

- [x] Foundation 核心 ORM 主键改为 `str UUID`，外键同步改为字符串 UUID。
- [x] Agent ORM / Schema 包含 `system_prompt`、`knowledge_base_ids`、`hermes_config`，状态默认值/枚举对齐 `created|idle|active|error`。
- [x] ModelProfile ORM / Schema 使用 `model`、`parameters`，不再暴露 `model_name` 契约。
- [x] ToolsetProfile ORM / Schema 包含 `disabled_toolsets`、`guardrails_config`。
- [x] Token reset 对进程环境变量 `PLATFORM_API_TOKEN` 场景返回明确错误，不声称旧 Token 已失效。
- [x] Runtime summary 不再暴露本地 `.hermes` 绝对路径。

### 2.2 测试门禁

- [x] 后端至少 16 条测试全部通过，覆盖 UUID、Spec 字段、env-token reset 边界。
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
