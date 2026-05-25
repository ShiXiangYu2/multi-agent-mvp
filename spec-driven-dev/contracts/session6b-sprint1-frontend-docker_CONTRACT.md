# TASK_CONTRACT: Sprint 1 前端 + Docker Compose 补齐

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Spec: `specs/v2.0-foundation.md` + `specs/v2.0-ui-ux-design.md`
> 关联 Tasks: `tasks/v2.0-foundation-tasks.md` Phase 5 + Phase 6
> 生成时间：2026-05-24

---

## 1. 目标

补齐 Sprint 1 Foundation 剩余缺口：前端 UI 基础骨架、路由、核心页面和 Docker Compose 部署。

---

## 2. 完成条件

### 2.1 前端基础

- [ ] 安装所有缺失依赖（react-router-dom, zustand, ky, @tanstack/react-query, react-markdown, remark-gfm, react-syntax-highlighter, chart.js, react-chartjs-2, zod, dayjs）
- [ ] `npm run build` 无 TypeScript 报错
- [ ] 路由系统：React Router v6 + 嵌套路由（工作台 / Agent / 知识库 / 设置）
- [ ] 全局布局：侧边栏 240px + 顶栏 56px + 内容区
- [ ] AuthGuard：Token 校验守卫
- [ ] API 客户端：ky 实例，自动注入 Bearer Token
- [ ] Zustand stores：agentStore, chatStore, kbStore, uiStore

### 2.2 前端页面

- [ ] Dashboard 首页（KPI 卡片 + 最近对话占位）
- [ ] Agent 列表页（搜索/筛选/表格/分页）
- [ ] Agent 创建/编辑表单（基础字段）
- [ ] SSE 对话界面（消息列表 + 输入区，基础 fetch 消费 SSE）
- [ ] 知识库列表页
- [ ] 设置页
- [ ] 保留现有 v2.2 企服工作台作为默认首页

### 2.3 Docker Compose

- [ ] `backend/Dockerfile` 构建成功
- [ ] `frontend/Dockerfile` + Nginx 构建成功
- [ ] `docker-compose.yml` 编排前后端正常通信

### 2.4 测试与质量

- [ ] `npm run build` 通过
- [ ] 后端 `python3 -c "import src"` 无错误
- [ ] 无 `TODO`/`FIXME`/`print()` 残留
- [ ] 无 `except: pass` 裸捕获

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `backend/src/models/` 下已完成审核的模型文件

---

## 3. 验证命令

```bash
# 前端构建
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp/frontend && npm run build

# 后端导入检查
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp/backend && .venv/bin/python -c "import src"

# Docker 构建
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && docker build -t mvp-backend -f backend/Dockerfile backend
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && docker build -t mvp-frontend -f frontend/Dockerfile frontend

# 质量检查
grep -r "TODO\|FIXME\|print(" backend/src --include="*.py" | grep -v __pycache__
grep -r "TODO\|FIXME\|console.log(" frontend/src --include="*.ts" --include="*.tsx" | grep -v node_modules
```

---

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```
Agent 签名: Claude Code
日期: 2026-05-24
```
