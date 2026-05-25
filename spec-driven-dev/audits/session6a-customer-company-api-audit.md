# 审计报告：Session6A 客户企业 API

> 审计日期：2026-05-24 | 审计范围：backend CustomerCompany API + service + schemas + tests
> 关联 Spec：`specs/v2.2-business-service-ai-saas.md`
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 2.1
> 关联合同：`contracts/session6a-customer-company-api_CONTRACT.md`
> 关联宪法：`CONSTITUTION.md` v2.3

---

## 审计结论

| 审计项 | 结果 | 说明 |
|--------|------|------|
| 宪法合规 | ✅ | API 使用 `/api/v1/...`、async route、Pydantic v2 schema、Bearer auth、统一错误 envelope |
| Spec 一致 | ✅ | 覆盖客户企业 CRUD、分页列表、单企业查询、联系人新增/更新/删除 |
| 代码质量 | ✅ | Service 分层清晰，无 TODO/FIXME/print()/裸异常吞噬 |
| 安全检查 | ✅ | 路由受 `verify_token` 保护；缺失/无效 token 返回统一 401 |
| 测试门禁 | ✅ | 客户 API 专项 12 条通过；后端全量 93 条通过 |
| 整体结论 | ✅ 通过 | 可进入任务 2.2 服务目录与服务工单 API |

---

## 发现汇总

### 🔴 必须修复

无。审计中发现的请求校验错误格式问题已在本会话修复。

### 🟡 非阻断观察

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/services/customer_company_service.py:38` | `tenant_id` 目前由 service 默认写入 `"default"`；对内部 MVP 可接受，但尚未形成真实 Tenant / Partner 权限过滤。 | 在伙伴版、客户门户或多租户账号体系进入开发前，引入认证上下文中的 tenant/partner，并给 list/get/update/delete 增加权限边界测试。 |

---

## 宪法合规审计

- [x] REST 路径版本化：`backend/src/api/main.py` 统一挂载 `settings.api_v1_prefix`，客户路由为 `/api/v1/customer-companies`。
- [x] FastAPI async：所有客户企业和联系人 endpoint 均为 `async def`。
- [x] Pydantic v2：请求/响应 schema 使用 `BaseModel`、`Field`、`ConfigDict(from_attributes=True)`。
- [x] 统一错误格式：`PlatformException`、认证错误、请求校验错误均返回 `{"error": {"code", "message", "detail"}}`。
- [x] 静态 Bearer Token 鉴权：router dependencies 注入 `Depends(verify_token)`。
- [x] 无 TODO/FIXME/print()/裸异常吞噬。

## Spec 一致性审计

- [x] `POST /api/v1/customer-companies` 可创建客户企业。
- [x] `GET /api/v1/customer-companies?page=1&page_size=20` 可分页列出客户企业并包含联系人列表。
- [x] `GET /api/v1/customer-companies/{id}` 可查询单个客户企业并包含联系人列表。
- [x] `PUT /api/v1/customer-companies/{id}` 可更新客户企业字段。
- [x] `DELETE /api/v1/customer-companies/{id}` 可删除客户企业，并通过 ORM cascade 删除联系人。
- [x] `POST /api/v1/customer-companies/{id}/contacts` 可新增联系人。
- [x] `PUT /api/v1/customer-companies/{id}/contacts/{contact_id}` 可更新联系人。
- [x] `DELETE /api/v1/customer-companies/{id}/contacts/{contact_id}` 可删除联系人。
- [x] Non-goals：未实现自动税务结论、自动报税、法律意见或政府平台提交。

## 本次修复

- `backend/src/api/errors.py`：新增 `RequestValidationError` handler，将 FastAPI 默认 422 `detail` 响应转换为平台统一 `VALIDATION_ERROR` envelope。
- `backend/src/main.py`：注册请求校验错误处理器。
- `backend/tests/test_customer_companies_api.py`：补充无效 payload 和缺失 token 回归测试。
- `contracts/session6a-customer-company-api_CONTRACT.md`：修正验证命令中的实际测试文件名。

## 验证记录

```bash
backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src; print('Backend OK')"
# Backend OK

backend/.venv/bin/python -m pytest backend/tests/test_customer_companies_api.py -q
# 12 passed

backend/.venv/bin/python -m pytest backend/tests/ -q
# 93 passed, 75 warnings

./scripts/stophook.sh --backend
# Backend 编译通过
# 质量门禁通过
# Backend tests: 93 passed, 75 warnings
# 合同所有项目已标记完成
# StopHook 全部通过
```

## 备注

- 75 个 warnings 来自 Chroma 依赖内部 Pydantic deprecation，不属于客户企业 API 变更。
- 本次不修改 `CONSTITUTION.md`，也未修改已审计通过的 ORM 模型字段。
