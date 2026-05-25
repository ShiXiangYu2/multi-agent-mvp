# TASK_CONTRACT: Session 1C Foundation Readiness

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` → 任务 1.1、1.2 的启动准备范围
> 生成时间：2026-05-23

---

## 1. 目标

补齐 agentic engineering 开工所需的最小后端和前端工程骨架，使 Foundation Session 1 可以按合同、测试和 StopHook 继续实施。

## 2. 完成条件

### 2.1 功能验收

- [x] 后端存在 `backend/pyproject.toml`、`backend/src/main.py`、`backend/src/config.py`、`backend/src/database.py`。
- [x] 后端 FastAPI app 可导入，`GET /health` 返回健康状态。
- [x] 后端统一错误格式和基础认证依赖已就绪。
- [x] 前端存在 `frontend/package.json`、`vite.config.ts`、`tsconfig.json`、`src/main.tsx`、`src/App.tsx`。
- [x] 前端首屏使用 Ant Design 5 组件和 Foundation 状态视图。
- [x] git 仓库已初始化，便于后续 diff / review / session 交付。

### 2.2 测试门禁

- [x] 后端至少 4 条测试全部通过：health check、settings 加载、auth 无 token、PlatformException 格式。
- [x] 前端 `npm run build` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本次只补齐可构建骨架，不启动浏览器截图；后续 UI Session 按前端合同执行截图验证。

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
PYTHONPATH=backend python3 -m pytest backend/tests/ -q
python3 -c "import sys; sys.path.insert(0, 'backend'); from src.main import app; print(app.title)"
cd frontend && npm install && npm run build
./scripts/stophook.sh --full
```

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```text
Agent 签名: Codex
日期: 2026-05-23
```
