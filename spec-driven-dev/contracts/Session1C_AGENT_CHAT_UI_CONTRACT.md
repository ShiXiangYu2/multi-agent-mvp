# TASK_CONTRACT: Session 1C Agent Chat UI and Runtime Visibility

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` → 任务 1.2、2.0 可视化补齐；`tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 3.1、3.5 前端入口补齐
> 生成时间：2026-05-23

---

## 1. 目标

补齐企服协同工作台中的 AI Chat / 知识助手入口、Agent 智能体可视化和 Hermes 底层运行时说明，让产品界面与平台架构主线一致。

## 2. 完成条件

### 2.1 功能验收

- [x] 后端提供 `/api/v1/runtime/summary`，返回默认 Runner、Hermes 可用性、Agent 能力和当前实现阶段。
- [x] 前端主导航包含工作台、客户、工单、材料、AI Chat、Agent 智能体、知识助手。
- [x] 页面存在可输入问题的 AI Chat 面板，展示企服协同场景的助手回复和人审边界。
- [x] 页面存在 Agent 智能体面板，说明平台内置企服知识助手、材料预审专员、客户跟进专员，并标明 Runner 为 Hermes。
- [x] 页面明确底层 Hermes 处于 Runner/Adapter 已接入状态，后续 Pipeline/RAG Session 完成后接入真实流式调用。

### 2.2 测试门禁

- [x] 后端至少 6 条测试全部通过。
- [x] 前端 `npm run build` 通过。
- [x] StopHook `--full` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本次使用构建验证；本地 dev server 可打开 `http://127.0.0.1:5173/` 人工查看。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`
- `.hermes/`

## 3. 验证命令

```bash
PYTHONPATH=backend python3 -m pytest backend/tests/ -q
cd frontend && npm run build
./scripts/stophook.sh --full
```

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```text
Agent 签名: Codex
日期: 2026-05-23
```
