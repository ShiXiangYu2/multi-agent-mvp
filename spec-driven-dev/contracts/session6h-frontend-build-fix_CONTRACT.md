# TASK_CONTRACT: 前端构建修复

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` -> Phase 5 前端 UI 构建门禁
> 生成时间：2026-05-25

---

## 1. 目标

修复当前前端 TypeScript 构建错误，使 `npm run build` 重新通过，为后续 v2.2 工作台页面开发提供稳定基础。

## 2. 完成条件

### 2.1 功能验收

- [ ] 修复 `frontend/src/api/client.ts` 的 ky hook 类型错误。
- [ ] 保持 Bearer Token 自动注入。
- [ ] 保持 401 清理 token 并刷新页面行为。
- [ ] 保持 GET/PUT/DELETE 的重试配置。

### 2.2 测试门禁

- [ ] `cd frontend && npm run build` 通过。
- [ ] 后端导入检查通过，确认本 session 未破坏后端。

### 2.3 质量门禁

- [ ] 无 `TODO`/`FIXME`/`console.log(` 残留。
- [ ] 无不必要的 `any` 类型。

### 2.4 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `backend/src/models/` 下已完成审核的模型字段
- 与前端构建修复无关的后端实现文件

---

## 3. 验证命令

```bash
# 前端构建
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp/frontend && npm run build

# 后端导入检查
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src"

# 质量检查
cd /Users/shixiangyu/Desktop/项目开发/multi-agent-mvp && rg "TODO|FIXME|console\\.log\\(" frontend/src -g '*.ts' -g '*.tsx'
```

---

## 4. 合同确认

> 我确认理解本合同中的完成条件。除非所有条件标记为 ✅，否则不允许终止当前 Session。

```
Agent 签名: Codex
日期: 2026-05-25
```
