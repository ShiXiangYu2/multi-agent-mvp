# 审计报告：Session2C Foundation Models, Schemas, and Token Reset

> 审计日期：2026-05-23 | 审计范围：backend + SDD contract/tracker
> 关联 Spec：`spec-driven-dev/specs/v2.0-foundation.md`
> 关联合同：`spec-driven-dev/contracts/Session2C_FOUNDATION_MODELS_SCHEMAS_CONTRACT.md`

---

## 审计结论

| 审计项 | 结果 | 说明 |
|--------|------|------|
| 宪法合规 | ⚠️ | 基础质量门禁通过，但数据契约会影响后续 API / Hermes 配置路径。 |
| Spec 一致 | ❌ | Foundation 核心模型与 `v2.0-foundation.md` §6 存在阻断级不一致。 |
| 代码质量 | ⚠️ | 可导入、可建表、测试通过；但字段命名和边界测试不足。 |
| 安全检查 | ⚠️ | Token reset 基础路径可用，但环境变量 Token 场景存在边界风险。 |
| **整体结论** | **不通过** | 不建议直接进入 Agent CRUD / API 开发。 |

---

## 验证记录

- `./scripts/stophook.sh --full`：通过，后端 15 条测试通过，前端 build 通过。
- 独立审计代理执行只读检查：Schema/ORM 导入验证、静态搜索、测试收集。
- 本地补充验证：`.env` Token 重置后旧 Token 被拒绝，新 Token 可用；该验证不覆盖进程环境变量 Token 场景。

---

## 发现汇总

### 🔴 必须修复（4 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/models/agent.py:19`、`backend/src/models/model_profile.py:18`、`backend/src/schemas/agent.py:43` | Spec 要求核心模型 `id: str (UUID, PK)`，当前 ORM/Schema 使用 `int`。 | 在进入 CRUD 前统一改为 UUID 字符串主键，避免 API 路径和响应体返工。 |
| 2 | `backend/src/models/agent.py:22`、`:24`、`:33`、`backend/src/schemas/agent.py:15` | Agent 数据契约与 Spec 不一致：当前为 `behavior_rules`、单个 `knowledge_base_id`、无 `hermes_config`、默认 `draft`；Spec 要求 `system_prompt`、`knowledge_base_ids`、`hermes_config`、`created|idle|active|error`。 | 按 `v2.0-foundation.md` §6 对齐 Agent ORM 和 Schema。 |
| 3 | `backend/src/models/model_profile.py:21`、`:24`、`backend/src/models/toolset_profile.py:21`、`backend/src/schemas/model_profile.py:15` | ModelProfile/ToolsetProfile 字段与 Spec 不一致：缺少 `parameters`、`disabled_toolsets`、`guardrails_config`，并使用 `model_name`/`guardrails` 代替 Spec 字段。 | 先统一存储字段和 API Schema，再开发 Settings CRUD。 |
| 4 | `backend/src/auth.py:64`、`:85`、`backend/src/config.py:22` | Token reset 只写 `.env`；如果 `PLATFORM_API_TOKEN` 来自进程环境变量，旧 Token 可能继续优先被读取，无法做到“旧 Token 立即失效”。 | 明确 env-token 不支持 API reset 并返回错误，或引入运行时 token store，使 reset 后验证只使用新 Token。 |

### 🟡 建议修复（3 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/api/v1/runtime.py:39`、`:80` | Runtime summary 未鉴权且返回本地 `.hermes` 绝对路径。 | 为 runtime summary 加鉴权，或移除绝对路径只返回能力状态。 |
| 2 | `backend/src/schemas/chat.py:21` | Chat Schema 尚未覆盖 SSE Spec 中的 `conversation_id`、`knowledge_base_ids`、`last_event_id`。 | 在 SSE Session 前补齐 ChatRequest 契约。 |
| 3 | `backend/tests/test_foundation_models_schemas.py` | 测试覆盖了可用路径，但未覆盖 Spec 字段对齐、UUID 类型、env-token reset 边界。 | 修复模型后补充契约测试。 |

### 🔵 改进建议（4 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/schemas/*.py` | 状态、runner、provider、routing strategy 等字段目前仅是 `str`。 | 使用 `Literal` 或 Enum 收窄取值。 |
| 2 | `backend/src/models/model_profile.py` | API Key 加密字段存在，但 Fernet 加密工具和 CRUD 流程未实现。 | ModelProfile CRUD 前补加密工具和“不返回原始 API Key”测试。 |
| 3 | `scripts/stophook.sh` | 质量门禁未覆盖裸 `raise Exception`、`except Exception: pass`。 | 后续增强 StopHook 静态规则。 |
| 4 | `backend/tests/test_foundation_readiness.py` | 测试向全局 `app` 动态添加临时路由。 | 后续改为独立 app fixture，避免测试间污染。 |

---

## 与 Spec 的主要差异

| Spec 要求 | 实际实现 | 结论 |
|-----------|----------|------|
| `id: str (UUID, PK)` | 多数模型为 `Integer` 主键 | 不一致 |
| Agent `system_prompt` | `behavior_rules` | 不一致 |
| Agent `knowledge_base_ids: JSON` | `knowledge_base_id` 单 FK | 不一致 |
| Agent `hermes_config: JSON` | 缺失 | 不一致 |
| Agent `status: created|idle|active|error` | 默认 `draft` | 不一致 |
| ModelProfile `model` + `parameters` | `model_name` + 独立 temperature/max_tokens | 不一致 |
| ToolsetProfile `disabled_toolsets` / `guardrails_config` | 缺失 / `guardrails` | 不一致 |

---

## 审计结论

Session2C 已经完成了“基础可运行”的模型、Schema 和 Token reset 骨架，且本地 StopHook 通过；但 Foundation 数据契约偏离 Spec，会直接影响下一阶段 Agent CRUD、ModelProfile CRUD、ToolsetProfile CRUD 和 Hermes 配置验证。

**结论：不通过。**

建议先开一个小修复 Session：`Session2C_FIX_FOUNDATION_DATA_CONTRACT`，完成 UUID 主键、Agent / ModelProfile / ToolsetProfile 字段对齐、Token reset env-token 边界处理和对应契约测试。修复通过后，再进入 Agent CRUD / API 开发。
