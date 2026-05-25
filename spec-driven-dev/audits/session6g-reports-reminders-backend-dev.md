# 开发记录：Session6G 月报 / 交付报告 / 提醒后端

> 日期：2026-05-25  
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` -> 任务 4.1、4.2  
> 关联合同：`contracts/session6g-reports-reminders-backend_CONTRACT.md`

## 完成内容

- 新增 `backend/src/schemas/reporting.py`
  - 定义报告生成、报告读取、提醒生成、提醒读取 schema。
- 新增 `backend/src/services/report_generation_service.py`
  - 支持生成 `monthly_financial` 月报草稿。
  - 支持生成 `service_delivery` 交付报告草稿。
  - 自动计算任务、材料、缺失材料和风险指标。
  - 报告保持 `human_confirmed=false`、`visible_to_customer=false`。
- 新增 `backend/src/services/reminder_service.py`
  - 支持生成工单到期提醒。
  - 支持基于套餐服务周期生成续费提醒。
  - 支持基于缺失必需材料生成补材料提醒。
  - 提醒包含 AI 草稿消息和人工确认 metadata。
- 新增 API：
  - `POST /api/v1/service-orders/{service_order_id}/reports`
  - `GET /api/v1/service-orders/{service_order_id}/reports`
  - `POST /api/v1/service-orders/{service_order_id}/reminders/generate`
  - `GET /api/v1/service-orders/{service_order_id}/reminders`
- 新增 `backend/tests/test_reports_reminders_api.py`
  - 覆盖交付报告、月报、报告列表、无效周期、到期/续费/补材料提醒、提醒列表和错误 envelope。

## 验证记录

```bash
backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src"
# passed

backend/.venv/bin/python -m pytest backend/tests/test_reports_reminders_api.py -q
# 7 passed

backend/.venv/bin/python -m pytest backend/tests/ -q
# 124 passed, 109 warnings
```

## 范围说明

- 本 session 未实现前端报告中心页面；该部分属于 v2.2 Phase 3。
- 本 session 未实现报告发布、发送提醒或外部客户可见流程，只生成待人工确认的草稿和提醒。
- 本 session 未修改已审计 ORM 模型字段。
- 109 个 warnings 来自 Chroma 依赖内部 Pydantic deprecation，不属于本次报告/提醒变更。
