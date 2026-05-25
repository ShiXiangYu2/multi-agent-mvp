# 修复记录：Session3C ModelProfile Encryption Fix

> 日期：2026-05-23
> 关联合同：`contracts/Session3C_FIX_MODEL_PROFILE_ENCRYPTION_CONTRACT.md`
> 关联审计：`audits/session3c-agent-settings-crud-audit.md`
> 关联 Blocker：B08

## 修复范围

- 新增 `backend/src/security.py`，提供 Fernet 加密/解密工具。
- `PLATFORM_ENCRYPTION_KEY` 未配置时自动生成 Fernet key，并持久化到 `.env`，保证重启后可解密历史密文。
- `ModelProfileService` 在 create/update 时将 `api_key` 加密写入 `encrypted_api_key`。
- API 响应继续只返回 `api_key_configured`，不返回原始 `api_key`。
- 补充测试覆盖 create/update 数据库存储值不等于原始 API Key，且可用同一密钥解密。

## 验证

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 32 passed

./scripts/stophook.sh --full
# Backend import OK
# Frontend build OK
# Quality gate OK
# Backend tests: 32 passed
# Contract completed
```

## 结论

B08 开发修复已完成，阻断项已移入 `blockers.md` 已解决区。API 层仍需独立复审通过后，才能从“审计未通过”更新为“通过”。
