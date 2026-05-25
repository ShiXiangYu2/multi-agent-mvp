# 审计报告：Session6C 服务目录与服务工单 API

> 审计日期：2026-05-24 | 审计范围：backend ServiceCatalog / ServiceOrder API + service + schemas + tests
> 关联 Spec：`specs/v2.2-business-service-ai-saas.md`
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 2.2
> 关联合同：`contracts/session6c-service-catalog-orders-api_CONTRACT.md`
> 关联宪法：`CONSTITUTION.md` v2.3

---

## 审计结论

| 审计项 | 结果 | 说明 |
|--------|------|------|
| 宪法合规 | ✅ | API 使用 `/api/v1/...`、async route、Pydantic v2 schema、Bearer auth、统一错误 envelope |
| Spec 一致 | ✅ | 覆盖服务目录查询、五类服务线工单创建、工单查询/更新/删除、任务节点基础管理 |
| 代码质量 | ✅ | 分层清晰，无 TODO/FIXME/print()/裸异常吞噬 |
| 安全检查 | ✅ | 路由受 `verify_token` 保护；404/校验错误使用统一 envelope |
| 测试门禁 | ✅ | 任务专项 10 条通过；后端全量 103 条通过 |
| 整体结论 | ✅ 通过 | 可进入任务 2.3 材料清单与上传 API |

---

## 发现汇总

### 🔴 必须修复

无。

### 🟡 非阻断观察

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/services/service_catalog_order_service.py:111` | 工单从客户企业继承 `tenant_id` / `partner_id`，但 list/get/update/delete 尚未按租户上下文过滤。当前静态 token 内部 MVP 可接受。 | 进入多租户账号、伙伴版或客户门户前，补认证上下文中的 tenant/partner 过滤与越权测试。 |
| 2 | `backend/src/services/service_catalog_order_service.py:232` | `order_no` 由时间戳生成，已足够本地测试，但未显式处理极端并发冲突。 | 生产化前可增加短随机后缀或唯一冲突重试。 |

---

## 宪法合规审计

- [x] REST 路径版本化：`backend/src/api/main.py` 统一挂载 `settings.api_v1_prefix`，新增路由为 `/api/v1/service-catalogs` 和 `/api/v1/service-orders`。
- [x] FastAPI async：服务目录、服务工单、任务节点 endpoint 均为 `async def`。
- [x] Pydantic v2：请求/响应 schema 使用 `BaseModel`、`Field`、`Literal`、`ConfigDict(from_attributes=True)`。
- [x] 分页参数：列表接口使用 `page=1&page_size=20`。
- [x] 统一错误格式：业务 404 使用 `PlatformException`，请求校验错误由全局 `RequestValidationError` handler 转为 `VALIDATION_ERROR` envelope。
- [x] 静态 Bearer Token 鉴权：router dependencies 注入 `Depends(verify_token)`。
- [x] 无 TODO/FIXME/print()/裸异常吞噬。

## Spec 一致性审计

- [x] `GET /api/v1/service-catalogs` 可查询服务目录，响应包含套餐列表。
- [x] `GET /api/v1/service-catalogs/{id}` 可查询单个服务目录。
- [x] `POST /api/v1/service-orders` 可创建工商注册、代理记账报税、资质许可证办理、知识产权与法律咨询、企业变更与注销五类服务工单。
- [x] `GET /api/v1/service-orders` 可分页列出服务工单。
- [x] `GET /api/v1/service-orders/{id}` 可查询单个工单并包含客户企业、服务目录、套餐和任务节点。
- [x] `PUT /api/v1/service-orders/{id}` 可更新工单状态、优先级和进度元数据等字段。
- [x] `DELETE /api/v1/service-orders/{id}` 可删除工单，并通过 ORM cascade 删除任务节点。
- [x] 任务节点新增、更新、删除接口可用。
- [x] Non-goals：未实现材料清单生成、材料上传、AI 预审、自动税务/法律结论或政府平台提交。

## 验证记录

```bash
backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src; print('Backend OK')"
# Backend OK

backend/.venv/bin/python -m pytest backend/tests/test_service_catalog_orders_api.py -q
# 10 passed

backend/.venv/bin/python -m pytest backend/tests/ -q
# 103 passed, 75 warnings

./scripts/stophook.sh --backend
# Backend 编译通过
# 质量门禁通过
# Backend tests: 103 passed, 75 warnings
# 合同所有项目已标记完成
# StopHook 全部通过
```

## 备注

- 75 个 warnings 来自 Chroma 依赖内部 Pydantic deprecation，不属于本次服务目录/工单 API 变更。
- 本次审计未修改 `CONSTITUTION.md`，也未修改已审计通过的 ORM 模型字段。
