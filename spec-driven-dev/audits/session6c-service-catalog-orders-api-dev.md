# 开发记录：Session6C 服务目录与服务工单 API

> 日期：2026-05-24
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 2.2
> 关联合同：`contracts/session6c-service-catalog-orders-api_CONTRACT.md`

## 完成内容

- 新增 `backend/src/schemas/service_catalog_order.py`
  - 服务目录、服务套餐、服务工单、任务节点请求/响应 schema。
  - 工单状态和任务状态使用 `Literal` 收窄到模型支持范围。
- 新增 `backend/src/services/service_catalog_order_service.py`
  - 服务目录分页查询和单条查询。
  - 服务工单创建、分页查询、详情、更新、删除。
  - 工单任务节点新增、更新、删除。
  - 创建工单时从客户企业继承 `tenant_id` / `partner_id`，并支持自动生成 `order_no`。
- 新增 API 路由
  - `backend/src/api/v1/service_catalog.py`
  - `backend/src/api/v1/service_orders.py`
  - 已注册到 `backend/src/api/main.py`。
- 更新统一错误码
  - `SERVICE_CATALOG_NOT_FOUND`
  - `SERVICE_PACKAGE_NOT_FOUND`
  - `SERVICE_ORDER_NOT_FOUND`
  - `SERVICE_TASK_NOT_FOUND`
- 新增 `backend/tests/test_service_catalog_orders_api.py`
  - 覆盖服务目录查询、五类服务线工单创建、工单 CRUD、任务节点 CRUD、统一错误 envelope、删除工单级联任务。

## 验证记录

```bash
backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src; print('Backend OK')"
# Backend OK

backend/.venv/bin/python -m pytest backend/tests/test_service_catalog_orders_api.py -q
# 10 passed

backend/.venv/bin/python -m pytest backend/tests/ -q
# 103 passed, 75 warnings

./scripts/stophook.sh --backend
# Backend 编译通过
# 质量门禁通过
# Backend tests: 103 passed, 75 warnings
# 合同所有项目已标记完成
# StopHook 全部通过
```

## 范围说明

- 本 session 未实现材料清单生成、材料上传或 AI 预审；这些属于任务 2.3 / 2.4。
- 本 session 未修改已通过审计的 ORM 模型字段。
- 75 个 warnings 来自 Chroma 依赖内部 Pydantic deprecation，不属于本次变更。
