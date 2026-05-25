# 任务清单索引 / Task Index

> 最后更新：2026-05-23
> 所有 Sprint 的原子任务清单汇总。

---

## 活跃任务

| Sprint | 焦点 | 任务文件 | 任务数 | 预估工时 | 状态 |
|--------|------|---------|--------|---------|------|
| Sprint 1 | Foundation 基础架构 | [v2.0-foundation-tasks.md](v2.0-foundation-tasks.md) | 24 | ~17h | 🔜 待执行 |

> 当前产品方向已收敛为中小微企业服务协同 AI SaaS。Sprint 1 仍然复用通用平台任务，但这些任务现在被视为企服工作台的内部执行底座。

## 当前产品主线任务（待启动）

| 方向 | 焦点 | 任务文件 | 任务数 | 预估工时 | 状态 |
|------|------|---------|--------|---------|------|
| 企服 AI SaaS | 中小微企业服务协同 AI SaaS（客户企业 / 服务工单 / 材料预审 / 知识助手 / 客户门户） | [v2.2-business-service-ai-saas-tasks.md](v2.2-business-service-ai-saas-tasks.md) | 17 | ~11.5h | 🔜 待执行 |

## 骨架任务（待分解）

| Sprint | 焦点 | Spec 来源 | 任务文件 | 状态 |
|--------|------|----------|---------|------|
| Sprint 2 | 多 IM 平台接入 | [specs/future/v2.0-multi-channel.md](../specs/future/v2.0-multi-channel.md) | [v2.0-multi-channel-tasks.md](future/v2.0-multi-channel-tasks.md) | ✅ 已分解 22 任务 |
| Sprint 2 | DAG 工作流引擎 | [specs/future/v2.0-workflow-engine.md](../specs/future/v2.0-workflow-engine.md) | [v2.0-workflow-engine-tasks.md](future/v2.0-workflow-engine-tasks.md) | 📄 骨架待分解 |
| Sprint 3 | AI 评估与合规 | [specs/future/v2.0-evaluation.md](../specs/future/v2.0-evaluation.md) | [v2.0-evaluation-tasks.md](future/v2.0-evaluation-tasks.md) | 📄 骨架待分解 |

---

---

## 任务状态图例

| 标记 | 含义 |
|------|------|
| 🔜 待执行 | 任务已分解，等待开发执行 |
| 🔄 执行中 | 正在开发 |
| ✅ 已完成 | 全部通过验收 |
| 📄 骨架 | 仅创建了骨架文件，任务尚未分解 |

## 拆解原则

每个 Sprint 的 Tasks 应在启动该 Sprint 前，由其关联的 Spec + Plan 生成。遵循：
1. **粒度**：每个任务 ≤ 45 分钟
2. **可验证**：每个任务必须有可操作的验收条件
3. **独立性**：任务间依赖明确标注
4. **归属性**：每个任务明确到对应文件
