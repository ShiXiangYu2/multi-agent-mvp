# 开发记录：Session6D 材料清单与上传 API

> 日期：2026-05-24
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 2.3
> 关联合同：`contracts/session6d-materials-api_CONTRACT.md`

## 完成内容

- 新增 `backend/src/schemas/material.py`
  - 材料要求和材料提交元数据的创建、更新、读取 schema。
  - 材料来源、提交状态使用 `Literal` 收窄到模型支持范围。
- 新增 `backend/src/services/material_service.py`
  - 从服务目录 `material_template` 生成工单级材料清单。
  - 查询、人工新增、更新、删除材料要求。
  - 创建、查询、更新、删除材料提交元数据。
  - 校验材料要求和提交元数据必须属于同一个服务工单。
- 新增 `backend/src/api/v1/materials.py`
  - 挂载在 `/api/v1/service-orders/{service_order_id}/materials/...`。
  - 已注册到 `backend/src/api/main.py`。
- 更新统一错误码
  - `MATERIAL_REQUIREMENT_NOT_FOUND`
  - `MATERIAL_SUBMISSION_NOT_FOUND`
- 新增 `backend/tests/test_materials_api.py`
  - 覆盖清单生成、材料要求 CRUD、材料提交 CRUD、跨工单材料要求拒绝、删除材料要求级联删除提交元数据。

## 验证记录

```bash
backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src; print('Backend OK')"
# Backend OK

backend/.venv/bin/python -m pytest backend/tests/test_materials_api.py -q
# 5 passed

backend/.venv/bin/python -m pytest backend/tests/ -q
# 108 passed, 75 warnings

./scripts/stophook.sh --backend
# Backend 编译通过
# 质量门禁通过
# Backend tests: 108 passed, 75 warnings
# 合同所有项目已标记完成
# StopHook 全部通过
```

## 范围说明

- 本 session 未实现 AI 材料预审逻辑；该部分属于任务 2.4。
- 本 session 只保存上传材料元数据，不处理二进制文件上传或文件存储。
- 本 session 未修改已通过审计的 ORM 模型字段。
- 75 个 warnings 来自 Chroma 依赖内部 Pydantic deprecation，不属于本次材料 API 变更。
