# TASK_CONTRACT: Session 7A — Phase 3 Frontend Workbench Pages

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → Phase 3 (任务 3.1–3.4)
> 生成时间：2026-05-25

---

## 1. 目标

实现 v2.2 前端业务工作台的 4 个核心模块：导航更新、客户企业档案页面、服务工单中心页面、材料中心页面。对接已完成后端 API。

## 2. 完成条件

### 2.1 功能验收

- [x] **Task 3.1** AppLayout 侧边栏导航包含：工作台、客户企业、服务工单、材料中心、知识助手、Dashboard、Agent 管理、知识库、设置
- [x] **Task 3.1** App.tsx 路由注册 `/customers`、`/orders`、`/materials`、`/knowledge-assistant`、`/reports`
- [x] **Task 3.2** CustomerCompanyList 页面：搜索/筛选栏 + 企业表格（行业/规模/联系人/服务状态）+ 创建入口
- [x] **Task 3.2** CustomerCompanyDetail 页面：企业信息卡 + 联系人列表 + 服务记录 + 历史工单 Tab
- [x] **Task 3.3** ServiceOrderCenter 页面：服务类型 Tab 切换 + 工单表格（状态/负责人/截止时间）+ 创建工单入口
- [x] **Task 3.4** MaterialCenter 页面：材料清单 + 上传状态列表 + AI 预审结果展示 + 人工复核入口

### 2.2 测试门禁

- [x] 前端 TypeScript 编译无错误（`tsc -b`）
- [x] 前端 Vite build 无警告

### 2.3 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()`/`console.log()` 残留
- [x] 所有公共函数含类型注解
- [x] 代码风格对齐现有 frontend 代码（ky + Zustand + Ant Design 5）

### 2.4 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- 现有 Foundation 页面逻辑（AgentList/AgentForm/AgentChat/KnowledgeBase/Settings/Dashboard/Login）不做修改

---

## 3. 验证命令

```bash
cd frontend && npx tsc -b
cd frontend && npx vite build 2>&1 | tail -5
```

---

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```
Agent 签名: Claude Code
日期: 2026-05-25
```
