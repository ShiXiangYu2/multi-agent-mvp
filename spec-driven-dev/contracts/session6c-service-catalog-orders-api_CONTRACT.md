# TASK_CONTRACT: 服务目录与服务工单 API

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 2.2
> 生成时间：2026-05-24

---

## 1. 目标

实现服务目录查询与服务工单 REST API，支持五类 v2.2 服务线创建工单，并提供基础任务节点管理。

---

## 2. 完成条件

### 2.1 功能验收

- [x] `GET /api/v1/service-catalogs` 可查询服务目录，包含服务套餐列表。
- [x] `GET /api/v1/service-catalogs/{id}` 可查询单个服务目录。
- [x] `POST /api/v1/service-orders` 可创建工商注册工单。
- [x] `POST /api/v1/service-orders` 可创建代理记账报税工单。
- [x] `POST /api/v1/service-orders` 可创建资质许可证办理工单。
- [x] `POST /api/v1/service-orders` 可创建知识产权与法律咨询工单。
- [x] `POST /api/v1/service-orders` 可创建企业变更与注销工单。
- [x] `GET /api/v1/service-orders` 可分页列出服务工单。
- [x] `GET /api/v1/service-orders/{id}` 可查询单个工单，包含客户企业、服务目录、套餐和任务节点。
- [x] `PUT /api/v1/service-orders/{id}` 可更新工单。
- [x] `DELETE /api/v1/service-orders/{id}` 可删除工单，并级联删除任务节点。
- [x] `POST /api/v1/service-orders/{id}/tasks` 可新增任务节点。
- [x] `PUT /api/v1/service-orders/{id}/tasks/{task_id}` 可更新任务节点。
- [x] `DELETE /api/v1/service-orders/{id}/tasks/{task_id}` 可删除任务节点。

### 2.2 测试门禁

- [x] 至少 5 条 API 测试全部通过，覆盖服务目录查询、五类服务线工单创建、工单查询/更新/删除、任务节点增改删。
- [x] 后端全量测试通过。
- [x] `backend/.venv/bin/python -c "import src"` 无导入错误。

### 2.3 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解和 docstring。
- [x] 无 `except: pass` 裸捕获。
- [x] 错误响应使用统一 `PlatformException` / `VALIDATION_ERROR` envelope。

### 2.4 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `backend/src/models/` 下已完成审核的模型文件（仅读取，不修改字段）

---

## 3. 验证命令

```bash
# 编译/导入检查
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src"

# 任务专项测试
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -m pytest backend/tests/test_service_catalog_orders_api.py -q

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
日期: 2026-05-24
```
