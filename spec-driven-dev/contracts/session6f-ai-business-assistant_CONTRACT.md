# TASK_CONTRACT: AI 企服知识助手 API

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` -> 任务 2.5
> 生成时间：2026-05-25

---

## 1. 目标

实现内部 AI 企服知识助手 API，基于 Foundation RAG 查询 SOP、材料要求和报价口径，并返回可审计来源引用。

## 2. 完成条件

### 2.1 功能验收

- [x] `POST /api/v1/ai-assistant/query` 可接收内部用户问题并返回回答。
- [x] 请求可按 `knowledge_base_ids` 限定检索范围；未指定时检索全部知识库。
- [x] 回答必须包含来源引用 `citations`，引用包含 knowledge base、document、chunk、source、score。
- [x] 可查询 SOP、材料要求、报价口径类内容。
- [x] 无命中结果时返回低置信度响应，不编造答案。
- [x] 回答 metadata 必须标记 AI 边界：不输出税务/法律最终结论，不承诺审批结果或处理时限。

### 2.2 测试门禁

- [x] 至少 3 条专项 API 测试全部通过，覆盖来源引用、限定知识库、无命中低置信度。
- [x] 后端全量测试通过。
- [x] `backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src"` 无导入错误。

### 2.3 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解和 docstring。
- [x] 无 `except: pass` 裸捕获。
- [x] 错误响应使用统一 `PlatformException` / error envelope。

### 2.4 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `backend/src/models/` 下已完成审核的模型字段
- `frontend/` 下文件

---

## 3. 验证命令

```bash
# 编译/导入检查
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src"

# 任务专项测试
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -m pytest backend/tests/test_ai_business_assistant_api.py -q

# 后端全量测试
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -m pytest backend/tests/ -q

# StopHook 自检
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && ./scripts/stophook.sh --backend
```

---

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```
Agent 签名: Codex
日期: 2026-05-25
```
