# 开发记录：Session6E AI 材料预审服务

> 日期：2026-05-25  
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` -> 任务 2.4  
> 关联合同：`contracts/session6e-ai-material-review_CONTRACT.md`

## 完成内容

- 新增 `backend/src/ai/business_service_prompts.py`
  - 定义材料预审 prompt/policy 版本。
  - 明确 AI 仅做预审建议，必须等待人工确认。
- 新增 `backend/src/services/material_review_service.py`
  - 对服务工单材料执行规则化 AI 预审。
  - 支持 `passed`、`missing`、`expired`、`format_abnormal` 结果。
  - 预审结果落库到 `ChecklistReview`。
  - 上传材料预审后状态更新为 `ai_reviewed`。
  - 所有结果保留 `human_review_status=pending` 和审计 metadata。
- 扩展 `backend/src/schemas/material.py`
  - 新增 `ChecklistReviewRead` 响应模型。
- 扩展 `backend/src/api/v1/materials.py`
  - `POST /api/v1/service-orders/{service_order_id}/materials/reviews/run`
  - `GET /api/v1/service-orders/{service_order_id}/materials/reviews`
- 新增 `backend/tests/test_material_review_service.py`
  - 覆盖通过、缺失、过期、格式异常、列表查询和错误 envelope。

## 验证记录

```bash
backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src"
# passed

backend/.venv/bin/python -m pytest backend/tests/test_material_review_service.py -q
# 5 passed

backend/.venv/bin/python -m pytest backend/tests/ -q
# 113 passed, 75 warnings
```

## 范围说明

- 本 session 未接入真实 LLM 调用，当前为可审计的规则化 AI 预审建议实现。
- 本 session 未修改已审计 ORM 模型字段。
- 本 session 未实现人工复核 API；只保证 AI 预审结果等待人工确认。
- 75 个 warnings 来自 Chroma 依赖内部 Pydantic deprecation，不属于本次材料预审变更。
