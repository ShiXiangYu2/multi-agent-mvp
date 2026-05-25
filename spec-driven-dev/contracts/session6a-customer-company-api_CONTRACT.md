# TASK_CONTRACT: 客户企业 API (Customer Company API)

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 2.1
> 生成时间：2026-05-24
> 续作校验：2026-05-24，补齐统一请求校验错误处理与回归测试。

---

## 1. 目标

实现客户企业与联系人的完整 REST API，包括客户企业 CRUD 和嵌套联系人管理。

---

## 2. 完成条件

### 2.1 功能验收

- [x] `POST /api/v1/customer-companies` 可创建客户企业
- [x] `GET /api/v1/customer-companies` 可分页列出客户企业（含联系人列表）
- [x] `GET /api/v1/customer-companies/{id}` 可查询单个客户企业（含联系人列表）
- [x] `PUT /api/v1/customer-companies/{id}` 可更新客户企业
- [x] `DELETE /api/v1/customer-companies/{id}` 可删除客户企业（级联删除联系人）
- [x] `POST /api/v1/customer-companies/{id}/contacts` 可为企业添加联系人
- [x] `PUT /api/v1/customer-companies/{id}/contacts/{contact_id}` 可更新联系人
- [x] `DELETE /api/v1/customer-companies/{id}/contacts/{contact_id}` 可删除联系人

### 2.2 测试门禁

- [x] 至少 5 条测试全部通过（覆盖企业 CRUD + 联系人增删改）
- [x] `python3 -c "import src"` 无导入错误

### 2.3 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留
- [x] 所有公共函数含类型注解和 docstring
- [x] 无 `except: pass` 裸捕获
- [x] 错误响应使用统一 `PlatformException` 格式

### 2.4 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `backend/src/models/` 下已完成审核的模型文件（仅读取，不修改字段）

---

## 3. 验证命令

```bash
# 编译/导入检查
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp/backend && /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp/backend/.venv/bin/python -c "import src"

# 测试运行
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp/backend && /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp/backend/.venv/bin/pytest tests/test_customer_companies_api.py -v

# 质量检查
grep -r "TODO\|FIXME\|print(" backend/src --include="*.py" | grep -v __pycache__
```

---

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```
Agent 签名: Claude Code
日期: 2026-05-24
续作签名: Codex
续作日期: 2026-05-24
```
