# 审核验收流程 / Audit & Acceptance Workflow

> 本文件定义每个新增开发任务（Spec）的审核验收标准流程。
> 位置：`audits/` 与 `specs/`、`plans/`、`tasks/` 并列，构成开发四阶段闭环。

---

## 1. 四阶段闭环

每个新增功能从定义到发布，经历四个阶段：

```
specs/          plans/          tasks/          audits/
  │               │               │               │
  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐
  │  变更规范  │→ │  执行计划  │→ │  任务清单  │→ │  审核报告  │
  │ (做什么)   │  │ (怎么改)   │  │ (具体执行)  │  │ (验收确认)  │
  └───────────┘  └───────────┘  └───────────┘  └───────────┘
       ↑               ↑               ↑               ↑
   你确认 Spec     你确认 Plan      AI 执行代码    code-audit 审核
```

**审核验收是开发的最后一关**，没有通过审核的任务不能视为完成。

---

## 2. 审核目录结构

```
audits/
├── WORKFLOW-AUDIT.md                    ← 本文件：审核验收 SOP
├── AUDIT-TRACKER.md                     ← 审核进度总表
├── prd-review-spec.md                   ← PRD 级：全局审核规范（v1.0 全量）
├── prd-acceptance-checklist.md          ← PRD 级：全局验收清单（v1.0 全量）
│
├── templates/                           ← 审核模板
│   └── feature-audit-template.md        ← 新增功能审核报告模板（AI 使用）
│
├── v1.0-gap-closure-audit.md            ← 功能级：v1.0 Gap Closure 审核报告（待产出）
├── v1.1-xxx-audit.md                    ← 后续功能审核报告
└── ...
```

| 级别 | 文件 | 审核范围 | 什么时候用 |
|------|------|----------|-----------|
| **PRD 级** | `prd-review-spec.md` | 整个项目的全局规范 | 每次审核时作为基础参考 |
| **PRD 级** | `prd-acceptance-checklist.md` | v1.0 所有验收标准 | v1.0 全量发布前逐条勾选 |
| **功能级** | `{功能代号}-audit.md` | 单个新增功能 | 每个功能开发完成后 |

---

## 3. 新增开发的审核流程

### Step 1：开发完成，准备审核

开发会话完成一个功能的全部 Tasks 后，**不要关闭会话**。先确认：

- [ ] `tasks/` 中该功能的所有 Task 已勾选 `[x]`
- [ ] 代码已提交到本地
- [ ] 该功能的 Spec、Plan、Tasks 三文件完整

### Step 2：开启审核会话

关闭开发会话，**开启新的审核会话**，使用 `code-audit` skill：

```bash
# 新终端窗口
cd /path/to/multi-agent-platform
claude
```

审核会话中，AI 按以下顺序加载文件：

```
1. .claude/skills/code-audit/SKILL.md              → 审计方法论
2. spec-driven-dev/CONSTITUTION.md                  → 宪法约束
3. spec-driven-dev/specs/{功能代号}.md              → 本次变更规范
4. spec-driven-dev/audits/prd-review-spec.md        → PRD 级审核规范（参考）
5. spec-driven-dev/audits/{功能代号}-audit.md（如有）→ 功能级审核清单（参考）
```

### Step 3：执行四步审核

AI 按以下顺序执行：

```
Step A: 宪法合规检查
        └── 逐条检查 CONSTITUTION.md 中 [x] 条目是否在代码中落实

Step B: Spec 一致性检查
        └── API 路径/方法/参数是否与 Spec 一致
        └── 数据模型字段是否与 Spec 一致
        └── 是否意外实现了 Non-Goals

Step C: 代码质量检查
        └── 错误处理 / 类型安全 / 安全漏洞 / 边界情况
        └── 按 🔴阻断 🟡警告 🔵建议 分级

Step D: 输出审核报告
        └── 写入 audits/{功能代号}-audit.md
```

### Step 4：输出审核报告

审核报告写入 `audits/{功能代号}-audit.md`，格式：

```markdown
# 审核报告：{功能名称}

> 审计日期：{日期}
> 关联 Spec：specs/{功能代号}.md
> 审计结论：✅ 通过 / ⚠️ 有条件通过 / ❌ 不通过

---

## 审核摘要

| 审计项 | 结果 | 问题数 |
|--------|------|--------|
| 宪法合规 | ✅ / ⚠️ / ❌ | X 项 |
| Spec 一致 | ✅ / ⚠️ / ❌ | X 项 |
| 代码质量 | ✅ / ⚠️ / ❌ | 🔴X 🟡X 🔵X |

---

## 需要修复的问题

### 🔴 阻断（必须修复）
| # | 文件 | 问题 | 建议 |
|---|------|------|------|

### 🟡 警告（建议修复）
...

### 🔵 建议
...

---

## 验收结论

{是否可以进入下一阶段 / 合并 / 发布}
```

### Step 5：处理审核结果

| 结论 | 含义 | 后续操作 |
|------|------|----------|
| ✅ **通过** | 无阻断问题，功能达标 | 进入下一功能开发或发布流程 |
| ⚠️ **有条件通过** | 有警告和建议，但不影响核心功能 | 修复警告后进入下一阶段 |
| ❌ **不通过** | 有阻断问题 | 回到开发会话修复，重新审核 |

---

## 4. AI 执行审核的完整指令

当开启审计会话后，AI 应按以下指令执行审核。可以复制给 AI：

```
你正在执行一次新增功能审核。请严格按照以下步骤执行。

## 审计范围
- 本次审计的功能：{功能名称}
- 关联 Spec：spec-driven-dev/specs/{功能代号}.md
- 代码路径：{代码路径}

## 第 1 步：加载上下文
请依次读取以下文件：
1. spec-driven-dev/CONSTITUTION.md
2. spec-driven-dev/specs/{功能代号}.md
3. spec-driven-dev/audits/prd-review-spec.md（作为参考）
4. spec-driven-dev/audits/templates/feature-audit-template.md（作为报告模板）

## 第 2 步：宪法合规检查
1. 读取 CONSTITUTION.md 中所有标记为 [x] 的条目
2. 逐条检查代码是否真正符合该约束
3. 只检查与本功能相关的条目（无关的标为 ➖）

## 第 3 步：Spec 一致性检查
1. 对照 Spec 中的接口定义，检查代码中的 API 路径、方法、参数、响应格式
2. 对照 Spec 中的数据模型，检查表结构和字段
3. 对照 Spec 中的 Non-Goals，检查代码是否意外实现了不该做的功能

## 第 4 步：代码质量检查
1. 读取本次新增/修改的所有代码文件
2. 检查以下问题（按 🔴 🟡 🔵 分级）：
   - 🔴 阻断：未捕获异常、安全漏洞、敏感信息硬编码、SQL 注入
   - 🟡 警告：缺少类型注解、边界情况未处理、冗余代码
   - 🔵 建议：代码风格、命名规范、优化空间

## 第 5 步：验收条件检查
对照 tasks/{功能代号}-tasks.md 中每个 Task 的验收条件，逐条验证。

## 第 6 步：输出审核报告
使用 audits/templates/feature-audit-template.md 作为模板，
输出报告到 audits/{功能代号}-audit.md。
```

---

## 5. 新增功能的完整操作示例

假设你要新增"邮件通知"功能（v1.1）：

### 4.1 开发阶段（使用 spec-driven-dev）

```
第 1 步：写 Spec
  文件：specs/v1.1-email-notification.md
  内容：定义接口/模型/变更范围/Non-Goals

第 2 步：写 Plan（你确认 Spec 后）
  文件：plans/v1.1-email-notification-plan.md
  内容：文件变更清单 + 依赖顺序

第 3 步：写 Tasks（AI 生成）
  文件：tasks/v1.1-email-notification-tasks.md
  内容：≤45 分钟的原子任务 + 验收条件

第 4 步：AI 执行开发
  逐 Task 完成，逐个勾选 [x]
```

### 4.2 审核阶段（使用 code-audit）

```
第 5 步：开新会话，加载 code-audit skill
  加载：CONSTITUTION.md + specs/v1.1-email-notification.md

第 6 步：AI 执行四步审核
  宪法检查 → Spec 一致性 → 代码质量 → 输出报告

第 7 步：审核报告输出
  文件：audits/v1.1-email-notification-audit.md
```

---

## 6. 审核进度追踪表

在 `audits/` 下维护一个审核总表 `AUDIT-TRACKER.md`，追踪所有功能审核状态：

```markdown
# 审核进度总表

| 功能 | Spec | 开发完成 | 审核日期 | 审核结论 | 审核报告 |
|------|------|----------|----------|----------|----------|
| v1.0 Gap Closure | specs/v1.0-gap-closure.md | ⬜ | — | — | — |
| v1.1 邮件通知 | specs/v1.1-email-notification.md | ⬜ | — | — | — |
```

---

## 7. 常见问题

### Q1：审核报告有很多 🔴 阻断问题，怎么办？

修复后重新审核。不需要重新走完整开发流程，只需修复问题后启动一个新的简要审核会话，验证修复是否正确。

### Q2：一个功能拆成多个 Phase 开发，怎么审核？

每个 Phase 完成后单独审核，出独立的 Phase 审核报告。全部 Phase 完成后做一次总审。

```
Phase 1 完成 → Phase 1 审核报告
Phase 2 完成 → Phase 2 审核报告
全部完成     → 最终总审报告
```

### Q3：宪法的待办项 `[ ]` 算不算违规？

不算。宪法中的 `[ ]` 表示"待实现"，审核只检查 `[x]` 条目的执行情况。但如果代码实现了 `[ ]` 条目，可以建议更新宪法状态。

### Q4：审核不通过谁来负责修复？

开发会话。审核报告输出后，**回到开发会话**，由开发 AI 根据报告修复问题。修复后可以重新审核。

### Q5：PRD 级审核文件和功能级审核文件什么关系？

- **PRD 级**（`prd-review-spec.md`）是全局规范参考，每次审核都加载，但不修改
- **功能级**（`{功能代号}-audit.md`）是每次审核的输出产物，每个功能一个
- **审核模板**（`templates/feature-audit-template.md`）是 AI 执行审核时使用的报告模板

### Q6：新增一个功能时，完整的审核步骤是什么？

```
1. 在 spec-driven-dev/ 下创建 specs/{功能}.md、plans/{功能}-plan.md、tasks/{功能}-tasks.md
2. AI 执行开发，完成所有 Tasks
3. 关闭开发会话，开启审计会话
4. 审计 AI 加载 CONSTITUTION.md + specs/{功能}.md + 审核模板
5. 按模板逐项检查（宪法 → Spec 一致 → 代码质量 → 验收条件）
6. 输出审核报告到 audits/{功能}-audit.md
7. 更新 audits/AUDIT-TRACKER.md 状态
8. 根据审核结论决定是否进入下一阶段
```
