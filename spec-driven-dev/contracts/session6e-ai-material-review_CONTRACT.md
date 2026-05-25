# TASK_CONTRACT: AI 材料预审服务

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` -> 任务 2.4
> 生成时间：2026-05-25

---

## 1. 目标

实现服务工单材料的 AI 预审服务，对缺失、过期、格式异常材料给出 AI 建议，并保持人工确认边界。

## 2. 完成条件

### 2.1 功能验收

- [x] `POST /api/v1/service-orders/{id}/materials/reviews/run` 可对工单材料执行预审。
- [x] `GET /api/v1/service-orders/{id}/materials/reviews` 可查询预审结果。
- [x] 缺失必需材料生成 `missing` 预审结果。
- [x] 过期材料生成 `expired` 预审结果。
- [x] 文件类型不符合要求或元数据异常生成 `format_abnormal` 预审结果。
- [x] 通过预审的材料生成 `passed` 结果。
- [x] 所有预审结果必须标记为 AI 建议，`human_review_status` 保持 `pending`，不做最终业务裁决。

### 2.2 测试门禁

- [x] 至少 4 条专项测试全部通过，覆盖通过、缺失、过期、格式异常、人工确认边界。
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
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -m pytest backend/tests/test_material_review_service.py -q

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
