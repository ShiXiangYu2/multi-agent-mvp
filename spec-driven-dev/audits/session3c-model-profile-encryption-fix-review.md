# 复审报告：Session3C B08 ModelProfile API Key 加密修复

> 审计日期：2026-05-24
> 审计范围：B08 ModelProfile API Key 加密修复
> 关联 Spec：`spec-driven-dev/specs/v2.0-foundation.md`
> 关联合同：`spec-driven-dev/contracts/Session3C_FIX_MODEL_PROFILE_ENCRYPTION_CONTRACT.md`
> 关联原审计：`spec-driven-dev/audits/session3c-agent-settings-crud-audit.md`

## 审计信息

| 项目 | 内容 |
|------|------|
| 审计类型 | 独立 code-audit 复审 |
| 审计范围 | backend / B08 security fix only |
| 关联宪法版本 | `CONSTITUTION.md` v2.3 |
| 代码版本 | 当前仓库无可解析 HEAD；`git rev-parse HEAD` 返回 128，工作树为未提交文件状态 |
| 覆盖文件 | `backend/src/security.py`, `backend/src/services/model_profile_service.py`, `backend/src/api/v1/model_profiles.py`, `backend/tests/test_agent_settings_crud_api.py`, 合同与修复记录 |

## 审计结论

| 审计项 | 结果 | 说明 |
|--------|------|------|
| 宪法合规 | ✅ | 符合 §2.1 API Key 使用 `cryptography.fernet` 加密存储的已实现约束 |
| Spec 一致 | ✅ | 符合 v2.0 Foundation 对 `PLATFORM_ENCRYPTION_KEY`、Fernet、ModelProfile CRUD 的要求 |
| 代码质量 | ✅ | 未发现阻断级质量问题；公开函数具备类型注解和 docstring |
| 安全检查 | ✅ | create/update 不保存明文，API 响应不返回原始 `api_key` |
| 测试覆盖 | ✅ | 覆盖 create/update 密文存储与默认密钥生成持久化；本次审计额外验证重启后解密 |
| **整体结论** | **通过** | B08 已修复，可以解除该阻断 |

## 发现汇总

### 🔴 阻断（0 项）

未发现阻断级问题。

### 🟡 警告（0 项）

未发现必须在进入下一阶段前修复的警告问题。

### 🔵 建议（1 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/security.py:84` | 首次启动且未配置 `PLATFORM_ENCRYPTION_KEY` 时，密钥生成和写入 `.env` 没有文件锁或原子创建保护。单进程主路径可用，但多 worker/并发首请求下理论上可能生成两个不同 key。 | 后续生产化时用文件锁、原子 `O_EXCL` 创建，或启动阶段单点初始化密钥后再接收请求。 |

## 宪法合规审计

### §1.1 API 设计

- [x] API 路径使用 `/api/v1/...`：`model_profiles.py` 路由挂载在 `/settings/model-profiles`，由 v1 router 统一挂载。
- [x] FastAPI async：CRUD endpoint 均为 `async def`。
- [x] Pydantic v2 response_model：`ModelProfileRead` 不包含 `api_key` 或 `encrypted_api_key`。

### §2.1 基础安全

- [x] API Key 加密存储：`security.py:102` 使用 Fernet 加密，`model_profile_service.py:25` 和 `model_profile_service.py:71` 分别在 create/update 写入密文。
- [x] 密钥来源：`security.py:80` 优先读取 settings 中的 `platform_encryption_key`，未配置时 `security.py:84` 读取 `.env`，仍无配置时 `security.py:89` 生成 Fernet key 并 `security.py:90` 持久化。
- [x] 无硬编码生产密钥：未发现固定 fallback 明文密钥；测试中的 `TEST_ENCRYPTION_KEY` 仅用于测试依赖覆盖。

## Spec 一致性审计

| Spec 要求 | 实际实现 | 结论 |
|-----------|----------|------|
| 使用 `cryptography.fernet` 对称加密 API Key | `backend/src/security.py:9`, `security.py:95`, `security.py:102` | 一致 |
| 密钥从 `PLATFORM_ENCRYPTION_KEY` 读取 | `backend/src/config.py` 定义配置项，`security.py:80` 消费配置 | 一致 |
| 首次启动自动生成并持久化密钥 | `security.py:89-91` 生成、写入 `.env` 并清理 settings cache | 一致 |
| ModelProfile create/update 保存密文 | `model_profile_service.py:25-28`, `model_profile_service.py:71-72` | 一致 |
| API 响应不泄露原始 `api_key` | `model_profiles.py:35-40` 仅设置 `api_key_configured`；`ModelProfileRead` 无 `api_key` 字段 | 一致 |

## 代码质量与安全专项

- create 路径：请求体 `api_key` 被 `payload.model_dump(exclude={"api_key"})` 排除，再通过 `encrypt_secret()` 写入 `encrypted_api_key`。
- update 路径：普通字段更新排除 `api_key`，仅当 `payload.api_key is not None` 时重新加密覆盖 `encrypted_api_key`。
- DB 明文检查：测试直接通过依赖覆盖拿到同一测试 DB session，读取 `ModelProfile.encrypted_api_key` 后断言不等于原始 key，并可用同一密钥解密。
- 响应泄露检查：测试断言 create 响应不包含 `api_key`；schema 也不包含 `encrypted_api_key`。
- 错误依赖注入检查：`get_model_profile_service()` 同时注入 `get_db_session` 与 `get_settings`，测试 fixture 覆盖两者，未发现误用全局默认设置导致测试误判的问题。

## 测试覆盖审计

| 检查项 | 覆盖情况 |
|--------|----------|
| create 后 DB 不保存明文 | `test_model_profile_create_encrypts_api_key` 覆盖，断言密文非空、不同于 `sk-test`、可解密 |
| update 后 DB 不保存明文 | `test_model_profile_update_encrypts_api_key` 覆盖，断言密文不同于 `sk-updated`、可解密 |
| API 响应不返回 `api_key` | CRUD 测试和 create 加密测试均覆盖 |
| 默认密钥生成与持久化 | `test_model_profile_encryption_key_is_generated_and_persisted` 覆盖 `.env` 写入和重复读取 |
| 重启后可解密 | 本次审计用独立命令额外验证：生成 key、加密、用新 `Settings(_env_file=env)` 读取同一 key 并解密成功 |

## 验证命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_agent_settings_crud_api.py -q -p no:cacheprovider
# 15 passed in 0.99s
```

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q -p no:cacheprovider
# 32 passed in 0.98s
```

```bash
./scripts/stophook.sh --full
# Backend import OK
# Frontend build OK
# Quality gate OK
# Backend tests: 32 passed
# Contract completed
# StopHook 全部通过
```

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend backend/.venv/bin/python -c "from pathlib import Path; from tempfile import TemporaryDirectory; from src.config import Settings; from src.security import encrypt_secret, decrypt_secret, get_or_create_encryption_key; d=TemporaryDirectory(); env=Path(d.name)/'.env'; s1=Settings(_env_file=None, platform_env_file=env); key1=get_or_create_encryption_key(s1); ciphertext=encrypt_secret('sk-restart-check', s1); s2=Settings(_env_file=env, platform_env_file=env); key2=get_or_create_encryption_key(s2); assert key1 == key2; assert decrypt_secret(ciphertext, s2) == 'sk-restart-check'; assert ciphertext != 'sk-restart-check'; print('restart decrypt ok')"
# restart decrypt ok
```

## 最终判断

B08 已真正修复：ModelProfile create/update 均使用 Fernet 密文写入，数据库不保存请求中的原始 `api_key`，API 响应不泄露原始 key；未配置 `PLATFORM_ENCRYPTION_KEY` 时会自动生成并持久化，审计已验证重启后可解密。建议将 Session3C 的 B08 复审状态标记为通过。
