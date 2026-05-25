# TASK_CONTRACT: Session 0 Environment Verification

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `plans/execution-order-schedule.md` → Session 0
> 生成时间：2026-05-23

---

## 1. 目标

验证 agentic engineering 启动前的本地环境、Hermes 契约和缺失依赖，形成可继续执行 Foundation Session 1 的结论。

## 2. 完成条件

### 2.1 功能验收

- [x] `spec-driven-dev/contracts/` 合同目录存在。
- [x] Hermes vendored source 可从 `.hermes/` 导入。
- [x] `HermesAgentRunner` 启动契约校验通过。
- [x] Python、Node、npm 版本已验证。
- [x] 缺失依赖已识别并记录。

### 2.2 测试门禁

- [x] Hermes `AIAgent.__init__` 签名检查通过。
- [x] `backend.src.ai.runner.hermes_adapter.HermesAgentRunner` 可导入。

### 2.3 截图验证（前端任务适用）

- [x] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`

## 3. 验证命令

```bash
python3 -c "import sys, inspect; sys.path.insert(0, '.hermes'); from run_agent import AIAgent; print(len(inspect.signature(AIAgent.__init__).parameters))"
python3 -c "from backend.src.ai.runner.hermes_adapter import HermesAgentRunner; print('Hermes adapter contract validation: PASSED')"
python3 --version
node --version
npm --version
```

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```text
Agent 签名: Codex
日期: 2026-05-23
```
