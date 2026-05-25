# 开发记录：Session5E 服务工单与任务节点模型

> 日期：2026-05-24
> 关联合同：`contracts/Session5E_BUSINESS_SERVICE_ORDER_TASK_MODELS_CONTRACT.md`
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 1.3

## 实现范围

- 新增 `backend/src/models/service_order.py`
  - `ServiceOrder` 使用 UUID 字符串主键。
  - 可关联客户企业、服务目录和可选服务套餐。
  - 支持待接单、处理中、待客户补材料、待人工复核、已完成、已取消等工单状态。
  - 覆盖负责人、截止时间、报价金额、材料快照、服务上下文和进度元数据。
- 新增 `backend/src/models/service_task.py`
  - `ServiceTask` 使用 UUID 字符串主键。
  - 通过 `service_order_id` 关联服务工单。
  - 支持待处理、处理中、阻塞、已完成、已跳过等任务状态。
  - 覆盖节点 key、标题、顺序、负责人角色、指派人、依赖节点和节点元数据。
- 更新相关关系：
  - `CustomerCompany.service_orders`
  - `ServiceCatalog.service_orders`
  - `ServicePackage.service_orders`
  - `ServiceOrder.tasks`
- 更新 `backend/src/models/__init__.py`
  - 导出 `ServiceOrder` / `ServiceTask` / 工单与任务状态集合。
- 新增 `backend/tests/test_business_service_order_task_models.py`
  - 覆盖表注册、客户/服务/套餐关系、状态集合、默认值和任务节点级联删除。

## 范围说明

- 本轮只完成任务 1.3 的 ORM 模型，不包含服务工单 API、材料模型或前端工单中心。
- `quoted_price_cents` 使用 `int` 分存储价格，符合项目编码规范。

## 验证

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_business_service_order_task_models.py -q
# 5 passed

PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 71 passed, 75 warnings

./scripts/stophook.sh --backend
# Backend import OK
# Quality gate OK
# Backend tests: 71 passed
# Contract completed
```

## 结论

Session5E 开发完成。建议下一步继续 v2.2 Phase 1 任务 1.4：材料与预审模型。
