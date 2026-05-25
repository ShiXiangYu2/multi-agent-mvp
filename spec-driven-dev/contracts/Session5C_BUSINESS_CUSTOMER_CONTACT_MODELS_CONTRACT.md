# TASK_CONTRACT: Session5C_BUSINESS_CUSTOMER_CONTACT_MODELS

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 1.1
> 生成时间：2026-05-24

---

## 1. 目标

实现 v2.2 企服业务主线的客户企业与联系人 ORM 模型，为后续服务目录、工单和客户企业 API 提供数据基础。

## 2. 完成条件

### 2.1 功能验收

- [x] `CustomerCompany` / `Contact` 可从 `src.models` 导入。
- [x] 企业与联系人一对多关系可表达，并支持级联删除联系人。
- [x] 客户企业模型包含租户 / 伙伴边界、企业基础信息、经营状态、证照元数据和账套元数据字段。
- [x] 联系人模型包含姓名、角色、手机号、邮箱、微信、是否主联系人和备注字段。

### 2.2 测试门禁

- [x] 新增至少 3 条任务 1.1 专项测试并全部通过。
- [x] 后端测试全部通过。
- [x] StopHook `--backend` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`
- `.hermes/`
- `.AstrBot-master/`
- `.teamclaw-main/`

---

## 3. 验证命令

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_business_customer_contact_models.py -q
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
./scripts/stophook.sh --backend
```

---

## 4. 合同确认

```text
Agent 签名: Codex
日期: 2026-05-24
```
