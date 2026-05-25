# 开发记录：Session5F 材料与预审模型

> 日期：2026-05-24
> 关联合同：`contracts/Session5F_BUSINESS_MATERIAL_REVIEW_MODELS_CONTRACT.md`
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 1.4

## 实现范围

- 新增 `backend/src/models/material_requirement.py`
  - `MaterialRequirement` 使用 UUID 字符串主键。
  - 可关联服务目录和可选服务工单。
  - 支持必填项、材料类型、排序、允许文件类型、验收规则、示例文件和来源。
- 新增 `backend/src/models/material_submission.py`
  - `MaterialSubmission` 使用 UUID 字符串主键。
  - 可关联服务工单和材料要求。
  - 支持提交人、文件名、内容类型、文件大小、存储 key、校验和、上传状态、过期时间和上传元数据。
- 新增 `backend/src/models/checklist_review.py`
  - `ChecklistReview` 使用 UUID 字符串主键。
  - 支持 AI 预审状态：通过、缺失、过期、格式异常、需人工判断、低置信度。
  - 支持独立人工复核状态：待复核、已通过、已驳回、需重传、豁免。
  - 存储 AI 置信度、发现项、建议、人工复核人、复核备注和复核时间。
- 更新关系映射：
  - `ServiceCatalog.material_requirements`
  - `ServiceOrder.material_requirements`
  - `ServiceOrder.material_submissions`
  - `ServiceOrder.checklist_reviews`
- 更新 `backend/src/models/__init__.py`
  - 导出 `MaterialRequirement` / `MaterialSubmission` / `ChecklistReview` 与相关状态集合。
- 新增 `backend/tests/test_business_material_review_models.py`
  - 覆盖表注册、材料清单 / 上传 / 预审关系、状态集合、默认值和工单级联删除。

## 范围说明

- 本轮只完成任务 1.4 的 ORM 模型，不包含材料清单 API、文件上传处理或 AI 预审服务实现。
- AI 预审结果只作为建议落库，人工复核状态独立存在，符合 v2.2 的 AI 边界要求。

## 验证

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_business_material_review_models.py -q
# 5 passed

PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 76 passed, 75 warnings

./scripts/stophook.sh --backend
# Backend import OK
# Quality gate OK
# Backend tests: 76 passed
# Contract completed
```

## 结论

Session5F 开发完成。建议下一步继续 v2.2 Phase 1 任务 1.5：沟通、报告与提醒模型。
