# TASK_CONTRACT: 材料清单与上传 API

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 2.3
> 生成时间：2026-05-24

---

## 1. 目标

实现服务工单材料清单生成与材料上传元数据 API，支撑后续 AI 材料预审。

---

## 2. 完成条件

### 2.1 功能验收

- [x] `POST /api/v1/service-orders/{id}/materials/checklist` 可从服务目录 `material_template` 生成工单材料清单。
- [x] `GET /api/v1/service-orders/{id}/materials/requirements` 可查询工单材料清单。
- [x] `POST /api/v1/service-orders/{id}/materials/requirements` 可人工新增材料要求。
- [x] `PUT /api/v1/service-orders/{id}/materials/requirements/{requirement_id}` 可更新材料要求。
- [x] `DELETE /api/v1/service-orders/{id}/materials/requirements/{requirement_id}` 可删除材料要求，并级联删除提交元数据。
- [x] `POST /api/v1/service-orders/{id}/materials/submissions` 可上传材料元数据。
- [x] `GET /api/v1/service-orders/{id}/materials/submissions` 可查询工单材料提交列表。
- [x] `PUT /api/v1/service-orders/{id}/materials/submissions/{submission_id}` 可更新材料提交状态或元数据。
- [x] `DELETE /api/v1/service-orders/{id}/materials/submissions/{submission_id}` 可删除材料提交元数据。

### 2.2 测试门禁

- [x] 至少 4 条 API 测试全部通过，覆盖清单生成、人工材料要求、上传元数据、提交更新/删除、错误 envelope。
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
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -m pytest backend/tests/test_materials_api.py -q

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
