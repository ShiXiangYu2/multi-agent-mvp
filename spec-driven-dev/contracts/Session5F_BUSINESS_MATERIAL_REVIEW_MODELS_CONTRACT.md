# TASK_CONTRACT: Session5F_BUSINESS_MATERIAL_REVIEW_MODELS

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 1.4
> 生成时间：2026-05-24

---

## 1. 目标

实现 v2.2 企服业务主线的材料要求、客户材料上传和 AI 预审 / 人工复核 ORM 模型，为后续材料清单 API 和 AI 材料预审服务提供数据基础。

## 2. 完成条件

### 2.1 功能验收

- [x] `MaterialRequirement` / `MaterialSubmission` / `ChecklistReview` 可从 `src.models` 导入。
- [x] 材料要求可关联服务目录和可选服务工单，并表达必填项、材料类型、验收规则和模板来源。
- [x] 材料上传可关联服务工单和材料要求，并表达文件元数据、上传状态、过期时间和提交人。
- [x] AI 预审状态可表达通过、缺失、过期、格式异常、需人工判断和低置信度。
- [x] 人工复核状态可表达待复核、已通过、已驳回、需重传和豁免。
- [x] 工单删除时可级联删除材料要求、材料上传和预审记录。

### 2.2 测试门禁

- [x] 新增至少 4 条任务 1.4 专项测试并全部通过。
- [x] 后端测试全部通过。
- [x] StopHook `--backend` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。
- [x] AI 预审结果必须可被人工复核状态覆盖，不作为最终裁决。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`
- `.hermes/`
- `.AstrBot-master/`
- `.teamclaw-main/`

---

## 3. 验证命令

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_business_material_review_models.py -q
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
./scripts/stophook.sh --backend
```

---

## 4. 合同确认

```text
Agent 签名: Codex
日期: 2026-05-24
```
