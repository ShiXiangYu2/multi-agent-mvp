# 审计报告：Session3C Agent Settings CRUD

> 审计日期：2026-05-23
> 审计范围：Agent CRUD / ModelProfile CRUD / ToolsetProfile CRUD
> 关联 Spec：`spec-driven-dev/specs/v2.0-foundation.md`
> 关联合同：`contracts/Session3C_AGENT_SETTINGS_CRUD_CONTRACT.md`

## 审计结论

**不通过。** CRUD 路由、service 分层、分页、鉴权、404 统一错误、测试数量均基本成立，但 ModelProfile API Key 未加密存储，违反 Foundation Spec 的安全要求。

## 阻断问题

| ID | 文件 | 问题 | 建议 |
|----|------|------|------|
| B08 | `backend/src/services/model_profile_service.py` | create/update 直接把请求中的 `api_key` 写入 `encrypted_api_key`，未使用 `cryptography.fernet`。 | 增加 Fernet 加密工具，密钥来自 `PLATFORM_ENCRYPTION_KEY` 或项目自动生成的等价配置；补测试确保数据库密文不等于原始 key。 |

## 非阻断建议

- `POST /settings/model-profiles/{id}/test` 目前只检查 `profile.model`，建议补明确可触发的 error 条件。
- 后续补 `RequestValidationError` 统一错误格式。
- Update schema 对显式 `null` 的处理后续需收紧。

## 验证

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_agent_settings_crud_api.py -q -p no:cacheprovider
# 12 passed

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider
# 29 passed
```
