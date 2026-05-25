# TASK_CONTRACT: Session 7B — Phase 3 Remaining Frontend Pages & Components

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → Phase 3 (BusinessWorkbench, ClientPortal, 业务组件)
> 生成时间：2026-05-25

---

## 1. 目标

完成 Phase 3 剩余的 3 个前端模块：运营工作台 BusinessWorkbench、外部客户门户 ClientPortal、以及业务通用组件库 components/business-service/。

## 2. 完成条件

### 2.1 功能验收

- [x] **BusinessWorkbench 页面**：今日待办列表（待处理工单/待补材料/AI预审队列）、逾期风险卡片、续费机会、KPI 概览
- [x] **ClientPortal 页面**：客户服务进度展示、待处理事项、材料缺失清单、最近报告列表
- [x] **business-service 组件**：共享的业务表格、状态标签、统计卡片等 3 个可复用组件（BusinessMetricCard, ServiceStatusTag, TodoList）

### 2.2 测试门禁

- [x] 前端 TypeScript 编译无错误（`tsc -b`）
- [x] 前端 Vite build 无错误

### 2.3 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()`/`console.log()` 残留
- [x] 所有公共函数含类型注解
- [x] 代码风格对齐现有 frontend 代码

### 2.4 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- 现有 Foundation 页面逻辑不做修改

---

## 3. 验证命令

```bash
cd frontend && npx tsc -b && npx vite build --logLevel error
```

---

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```
Agent 签名: Claude Code
日期: 2026-05-25
```
