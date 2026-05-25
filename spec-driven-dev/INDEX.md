# 文档目录 / Document Index

> 最后更新：2026-05-23
> 目录结构总览，便于快速定位文档。

---

## 四层体系

```
CONSTITUTION.md  (最高约束)
    → specs/     (定义"变更什么": 范围、接口合约、数据模型)
    → plans/     (定义"怎么改": 文件级变更清单、执行顺序、验证点)
    → tasks/     (定义"具体做什么": ≤45min 原子任务)
    → audits/    (验证"做对了没": 合规、质量、验收)
```

---

## 根目录文件

| 文件 | 说明 | 行数 | 状态 |
|------|------|------|------|
| [CONSTITUTION.md](CONSTITUTION.md) | 项目最高约束（不可违背） | 298 | ✅ v2.3 |

---

## specs/ — 变更规范

> 定义每个 Sprint 要"变更什么"：范围、接口合约、数据模型。

| 文件 | 关联 Sprint | 说明 | 行数 | 状态 |
|------|-----------|------|------|------|
| [v2.0-foundation.md](specs/v2.0-foundation.md) | Sprint 1 | 平台基础架构（FastAPI 骨架、Hermes 运行时、Pipeline/EventBus、RAG、API、部署） | 407 | ✅ v2.2 |
| [v2.0-ui-ux-design.md](specs/v2.0-ui-ux-design.md) | Sprint 1 | UI/UX 设计规范（主题、布局、6 个页面、SSE 交互、AI-Native 模式） | 353 | ✅ v1.0 |
| [v2.2-business-service-ai-saas.md](specs/v2.2-business-service-ai-saas.md) | 当前产品主线 | 中小微企业服务协同 AI SaaS PRD / Spec（工商注册、代理记账、资质/IP、变更注销；客户企业 / 服务工单 / 材料预审 / 客户门户） | 308 | 🔜 已纳入主线，待开发 |
| [v2.0-multi-channel.md](specs/future/v2.0-multi-channel.md) | Sprint 2 | 多 IM 平台接入（Feishu/DingTalk/WeCom/Slack/Telegram 适配器） | 444 | ✅ v1.0 |
| [v2.0-workflow-engine.md](specs/future/v2.0-workflow-engine.md) | Sprint 2 | DAG 工作流引擎（React Flow 画布、节点编排、条件分支） | 212 | ✅ v1.0 |
| [v2.0-evaluation.md](specs/future/v2.0-evaluation.md) | Sprint 3 | AI 评估与合规（Eval 数据集、模型漂移检测、安全审计） | 243 | ✅ v1.0 |

---

## plans/ — 执行计划

> 定义"怎么改"：文件级变更清单、执行顺序、验证点。

| 文件 | 关联 | 说明 | 行数 | 状态 |
|------|------|------|------|------|
| [v2.0-foundation-plan.md](plans/v2.0-foundation-plan.md) | Sprint 1 | Foundation 执行计划：目录结构、6 Phase 文件清单、验证点 | 402 | ✅ v2.1 |
| [frontend-implementation-plan.md](plans/frontend-implementation-plan.md) | Sprint 1 | 前端实现计划（技术栈、架构决策、数据流、路由） | 858 | ✅ v2.0 |
| [execution-order-schedule.md](plans/execution-order-schedule.md) | Sprint 1 | 执行顺序与排期（14 Session、并行化方案、质量门禁） | 724 | ✅ v2.1 |
| [agentic-workflow-guide.md](plans/agentic-workflow-guide.md) | Sprint 1 | Agentic Engineering 工作流指南（合同/StopHook/Compaction） | 172 | ✅ v1.0 |
| [v2.2-business-service-ai-saas-plan.md](plans/v2.2-business-service-ai-saas-plan.md) | 当前产品主线 | 企服服务协同 AI SaaS 执行计划（客户企业 / 工单 / 材料 / AI 助手 / 客户门户） | 118 | 🔜 待开发 |

---

## analysis/ — 设计与风险分析

> 设计补充说明和系统性分析报告（非执行计划，仅供决策参考）。

| 文件 | 说明 | 行数 | 状态 |
|------|------|------|------|
| [frontend-design-supplement.md](analysis/frontend-design-supplement.md) | 前端设计补充（组件层级、SSE 渲染、状态管理细节） | 1089 | ✅ v2.0 |

---

## tasks/ — 任务清单

> 定义"具体做什么"：≤45min 原子任务，含验收条件。

| 文件 | 关联 Sprint | 任务数 | 预估工时 | 状态 |
|------|-----------|--------|---------|------|
| [v2.0-foundation-tasks.md](tasks/v2.0-foundation-tasks.md) | Sprint 1 | 24 任务 | ~17h | ✅ v2.1 |
| [v2.2-business-service-ai-saas-tasks.md](tasks/v2.2-business-service-ai-saas-tasks.md) | 当前产品主线 | 17 任务 | ~11.5h | 🔜 待开发 |
| [v2.0-multi-channel-tasks.md](tasks/future/v2.0-multi-channel-tasks.md) | Sprint 2 | 22 任务 | ~9.75h | ✅ v2.0 |
| [v2.0-workflow-engine-tasks.md](tasks/future/v2.0-workflow-engine-tasks.md) | Sprint 2 | 待分解 | — | 📄 骨架 |
| [v2.0-evaluation-tasks.md](tasks/future/v2.0-evaluation-tasks.md) | Sprint 3 | 待分解 | — | 📄 骨架 |

> 状态图例：✅ 已审核 / 📄 骨架（待分解） / 🔜 待执行

---

## audits/ — 审核

> 验证"做对了没"：宪法合规、Spec 一致性、代码质量、验收。

| 文件 | 说明 | 行数 | 状态 |
|------|------|------|------|
| [AUDIT-TRACKER.md](audits/AUDIT-TRACKER.md) | 审核进度总表 | 80 | ✅ |
| [WORKFLOW-AUDIT.md](audits/WORKFLOW-AUDIT.md) | 审核验收流程标准 | 295 | ✅ |
| [templates/feature-audit-template.md](audits/templates/feature-audit-template.md) | 功能审核报告模板 | 192 | ✅ |

---

## design/ — 设计源文档

> 作为 specs/ 和 plans/ 的输入来源，定义了产品需求、架构和 UI/UX 设计。

| 文件 | 说明 | 行数 | 版本 |
|------|------|------|------|
| [PRD-multi-agent-platform-v1.0.md](design/PRD-multi-agent-platform-v1.0.md) | 历史产品需求文档；v2.2 已收敛为企服服务协同 AI SaaS | 2635 | v2.1 + v2.2 方向补充 |
| [architecture-design.md](design/architecture-design.md) | 架构设计（C4 模型 + ADR） | 1737 | v2.0 |
| [ui-ux-design.md](design/ui-ux-design.md) | UI/UX 设计系统 + 页面规范 | 1074 | v1.0 |

---

## prototype/ — 高保真原型

> 交互式 HTML 原型，可直接在浏览器打开，作为前端开发的视觉参考。

| 文件 | 说明 | 行数 | 大小 |
|------|------|------|------|
| [business-service-workbench-v2.2.html](prototype/business-service-workbench-v2.2.html) | 当前 v2.2 企服运营工作台原型（工作台 / 客户企业 / 服务工单 / 材料预审 / 知识助手 / 客户门户 / 报告提醒） | 995 | 34K |
| [index.html](prototype/index.html) | 历史 Foundation / Agent 平台视觉参考（Dashboard/Agent/对话/知识库/设置） | 3389 | 142K |

---

## demo/ — 演示材料

> 给管理层、客户或合作伙伴观看的演示视频和讲解材料。

| 文件 | 说明 | 时长 / 规格 | 大小 |
|------|------|-------------|------|
| [manager-demo-v2.2.mp4](demo/manager-demo-v2.2/manager-demo-v2.2.mp4) | 当前 v2.2 企服服务协同 AI SaaS 经理演示视频，中文旁白优先版 | 2:24 · 1920×1080 · 25fps | 5.1M |
| [manager-demo-v2.2-voice-fixed.mp4](demo/manager-demo-v2.2/manager-demo-v2.2-voice-fixed.mp4) | 同内容兼容文件名版本，避免播放器缓存旧文件 | 2:25 · 1920×1080 · 25fps | 5.2M |
| [narration-check.mp3](demo/manager-demo-v2.2/narration-check.mp3) | 单独旁白音频，用于确认解读声音源 | 2:24 · MP3 192kbps | 3.3M |
| [narration.txt](demo/manager-demo-v2.2/narration.txt) | 经理演示视频旁白文案 | — | — |
| [README.md](demo/manager-demo-v2.2/README.md) | 演示视频生成说明和设计决策 | — | — |

---

## archive/ — 归档

| 文件 | 说明 | 行数 |
|------|------|------|
| [project-drawbacks.md](archive/project-drawbacks.md) | 项目弊端与风险全景分析（已归档） | 881 |
| [astrbot-analysis.md](archive/astrbot-analysis.md) | AstrBot 项目分析（Pipeline/EventBus/RAG 模式参考，已归档） | 629 |
| [WORKFLOW.md](archive/WORKFLOW.md) | 开发 SOP / 9 阶段流程（已归档） | 668 |
| [ai-dev-factory-assessment.md](archive/ai-dev-factory-assessment.md) | AI Dev Factory 评估报告（Sprint 1 启动前一次性评估，已归档） | 246 |

---

## Sprint 与文档映射

| Sprint | 焦点 | Spec | Plan | Tasks | 状态 |
|--------|------|------|------|-------|------|
| Sprint 1 | Foundation 基础架构 | `specs/v2.0-foundation.md` + `specs/v2.0-ui-ux-design.md` + `specs/v2.2-business-service-ai-saas.md` | `plans/v2.0-foundation-plan.md` + `plans/frontend-implementation-plan.md` + `plans/execution-order-schedule.md` + `plans/v2.2-business-service-ai-saas-plan.md` | `tasks/v2.0-foundation-tasks.md` + `tasks/v2.2-business-service-ai-saas-tasks.md` | 🔜 **即将启动** |
| Sprint 2 | 多 IM 接入 + 工作流引擎 | `specs/future/v2.0-multi-channel.md` + `specs/future/v2.0-workflow-engine.md` | 待制定 | `tasks/future/v2.0-multi-channel-tasks.md`（22 任务已分解）+ `tasks/future/v2.0-workflow-engine-tasks.md`（骨架） | ⏳ 待启动 |
| Sprint 3 | AI 评估 + 合规 | `specs/future/v2.0-evaluation.md` | 待制定 | `tasks/future/v2.0-evaluation-tasks.md`（骨架） | ⏳ 待启动 |

---

## 使用指南

### 开始新 Session 时

```markdown
请按以下顺序加载文件：
1. spec-driven-dev/CONSTITUTION.md                    → 最高约束
2. spec-driven-dev/specs/{当前 Sprint}.md             → 当前 Sprint 规范
3. spec-driven-dev/plans/{对应 Plan}.md               → 执行计划
4. spec-driven-dev/tasks/{对应 Tasks}.md              → 任务清单
5. spec-driven-dev/plans/agentic-workflow-guide.md     → Agentic 工作流（合同/StopHook/Compaction）
6. spec-driven-dev/blockers.md（如存在）               → 继承的阻塞问题
7. .harness/templates/TASK_CONTRACT.template.md        → 生成当前 Session 合同
```

### 开发新功能时

```
1. 先看 CONSTITUTION.md → 理解不可违背约束
2. 再看 specs/{sprint}.md → 理解变更范围
3. 按 plans/{plan}.md → 确定文件清单
4. 按 tasks/{tasks}.md → 逐任务执行
5. 创建 TASK_CONTRACT → 从模板生成合同，保存到 contracts/{SESSION_ID}_CONTRACT.md
6. 执行 StopHook → 测试门禁 + 质量门禁 + 编译门禁 + 截图验证
7. 完成后触发 audits/ 审核流程
```
