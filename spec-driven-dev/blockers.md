# Blockers 清单

> 最后更新：2026-05-23
> 用于跨 Session 传递阻塞问题。没有阻塞时保留空表，便于 Compaction Recovery 和新 Session 启动检查。

## 活跃 Blockers

| ID | Session 来源 | 描述 | 优先级 | 状态 | 目标解决 Session |
|----|-------------|------|--------|------|-----------------|
| - | - | - | - | - | - |

## 观察项（非阻塞）

| ID | Session 来源 | 描述 | 建议处理 |
|----|-------------|------|----------|
| O01 | Foundation Readiness | 在仓库根目录 `python3` 为 3.12，但进入 `backend/` 后 PATH 可解析到系统 Python 3.9；本项目要求 Python 3.12。 | 已补充 `backend/.venv`，StopHook 会优先使用项目虚拟环境；人工命令也优先使用 `backend/.venv/bin/python`。 |
| O02 | Foundation Readiness | `chromadb` 尚未安装；本次准备未进入 RAG Session。 | 在 RAG Session 4.1 前安装并验证 `chromadb` / `rank-bm25` / embedding 依赖。 |
| O03 | 合规审查 | `cryptography` 已列为 backend 核心依赖但代码未使用；`platform_encryption_key` 已配置但无消费路径 | Agent Profile Session 中实现 Fernet 加密工具函数 |
| O05 | 合规审查 | 前端缺少 9 个 CONSTITUTION 要求的依赖（ky/zustand/react-router-dom/react-markdown/zod/@tanstack/react-query/chart.js 等） | 前端 Sprint 前统一补充 |
| O06 | Session 2C | 后端依赖已安装到 `backend/.venv`；直接使用系统 `python3` 仍可能缺少 `aiosqlite` 等依赖。 | 后端验证统一走 `backend/.venv/bin/python` 或 `./scripts/stophook.sh`。 |
| O07 | Session2D Code Audit | EventBus 当前是单 scheduler + `dispatch_once` 底座，尚未实现 scheduler mapping、长期 dispatch loop、背压和 DLQ。 | 真实多 Agent 路由或生产化 Pipeline 前补齐。 |
| O08 | Session2D Code Audit | PipelineScheduler 只记录超时，普通 Stage 异常仍会中断后续 Post stages。 | 接入真实 RAG/Hermes stage 前补异常隔离策略和测试。 |
| O09 | Session2D Code Audit | AgentPool 回收仅移除 runner，未调用显式 cleanup/close。 | 真实 Hermes 资源接入前扩展 Runner cleanup 协议。 |
| O10 | Session2D Code Audit | AuditBatchWriter 目前是内存队列占位，未持久化 SQLite 审计日志。 | 真实 Agent 调用链路前补异步批量持久化。 |

## 已解决观察项

| ID | Session 来源 | 描述 | 解决方式 |
|----|-------------|------|----------|
| O04 | 合规审查 / Session 2C | Token 未持久化到 `.env`，每次重启生成新 Token。 | `auth.py` 现在会生成并持久化 `PLATFORM_API_TOKEN`，并提供 `/api/v1/settings/reset-token` 轮换旧 Token。 |

## 已解决 Blockers

| ID | 描述 | 解决 Session | 解决方式 |
|----|------|-------------|---------|
| B01 | Foundation ORM/Schema 主键类型与 Spec 不一致：Spec 要求 `id: str (UUID, PK)`，当前实现多处为 `Integer`。 | Session2C_FIX_FOUNDATION_DATA_CONTRACT | 核心模型主键和外键改为字符串 UUID，并补 UUID 测试。 |
| B02 | Agent 数据契约与 Spec 不一致：缺少 `system_prompt`、`knowledge_base_ids`、`hermes_config`，状态默认值/枚举不符。 | Session2C_FIX_FOUNDATION_DATA_CONTRACT | Agent ORM/Schema 对齐 Spec 字段，状态收窄为 `created|idle|active|error`。 |
| B03 | ModelProfile/ToolsetProfile 契约与 Spec 不一致：缺少 `parameters`、`disabled_toolsets`、`guardrails_config`，字段命名不一致。 | Session2C_FIX_FOUNDATION_DATA_CONTRACT | ModelProfile 使用 `model`/`parameters`，ToolsetProfile 增加 `disabled_toolsets`/`guardrails_config`。 |
| B04 | Token reset 对进程环境变量 `PLATFORM_API_TOKEN` 场景无法保证旧 Token 立即失效。 | Session2C_FIX_FOUNDATION_DATA_CONTRACT | 进程环境变量 Token 场景下 reset API 返回 `VALIDATION_ERROR`，避免误报已轮换。 |
| B05 | ChannelBinding 与 Spec 不一致：`routing_strategy` 默认值应为 `fixed`，字段名应为 `config` 而不是 `channel_config`。 | Session2C_FIX_FOUNDATION_REMAINING_MODELS | 已改为 `routing_strategy='fixed'` 和 `config` 字段，并补测试。 |
| B06 | Document 与 Spec 不一致：字段应为 `file_path` 而不是 `storage_path`，Schema 也需同步。 | Session2C_FIX_FOUNDATION_REMAINING_MODELS | ORM 和 Schema 已改为 `file_path`，并补测试。 |
| B07 | AuditLog 与 Spec 不一致：应使用 `type/actor/action/input_data/output_data/metadata`，而不是 `event_type/input_summary/output_summary`。 | Session2C_FIX_FOUNDATION_REMAINING_MODELS | 已改为 Spec 字段，其中 ORM 属性 `metadata_json` 映射数据库列 `metadata`，并补测试。 |
| B08 | ModelProfile API Key 未加密存储：`api_key` 被直接写入 `encrypted_api_key`，违反 Fernet 加密要求。 | Session3C_FIX_MODEL_PROFILE_ENCRYPTION | 新增 Fernet 加密工具，未配置密钥时自动生成并持久化 `PLATFORM_ENCRYPTION_KEY`；ModelProfile create/update 均保存密文，并补测试验证密文不等于原始 key。 |
