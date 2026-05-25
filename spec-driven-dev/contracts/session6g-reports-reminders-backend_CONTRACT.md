# TASK_CONTRACT: 月报 / 交付报告 / 提醒后端

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` -> 任务 4.1、4.2
> 生成时间：2026-05-25

---

## 1. 目标

实现服务工单月报、交付报告和提醒生成后端能力，保持 AI 草稿必须人工确认的业务边界。

## 2. 完成条件

### 2.1 功能验收

- [x] `POST /api/v1/service-orders/{id}/reports` 可生成月报或交付报告。
- [x] `GET /api/v1/service-orders/{id}/reports` 可查询工单报告列表。
- [x] 报告包含 AI 草稿摘要、指标、风险提示，并保持 `human_confirmed=false`、`visible_to_customer=false`。
- [x] `POST /api/v1/service-orders/{id}/reminders/generate` 可生成到期、续费、补材料提醒。
- [x] `GET /api/v1/service-orders/{id}/reminders` 可查询工单提醒列表。
- [x] 提醒包含 AI 草稿消息和审计 metadata。

### 2.2 测试门禁

- [x] 至少 6 条专项 API 测试全部通过，覆盖交付报告、月报、到期提醒、续费提醒、补材料提醒和错误 envelope。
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
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -m pytest backend/tests/test_reports_reminders_api.py -q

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
