# TASK_CONTRACT: Session5E_BUSINESS_SERVICE_ORDER_TASK_MODELS

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 1.3
> 生成时间：2026-05-24

---

## 1. 目标

实现 v2.2 企服业务主线的服务工单与任务节点 ORM 模型，为后续服务工单 API、材料清单、沟通记录和内部工单中心提供数据基础。

## 2. 完成条件

### 2.1 功能验收

- [x] `ServiceOrder` / `ServiceTask` 可从 `src.models` 导入。
- [x] 服务工单可关联客户企业、服务目录和可选服务套餐。
- [x] 工单状态可表达待接单、处理中、待客户补材料、待人工复核、已完成、已取消等状态。
- [x] 任务节点状态可表达待处理、处理中、阻塞、已完成、已跳过等状态。
- [x] 服务工单与任务节点一对多关系可表达，并支持级联删除任务节点。
- [x] 工单包含负责人、截止时间、报价金额、材料快照和上下文元数据字段。

### 2.2 测试门禁

- [x] 新增至少 4 条任务 1.3 专项测试并全部通过。
- [x] 后端测试全部通过。
- [x] StopHook `--backend` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。
- [x] 价格字段使用 `int` 分，不使用 `float` / `Decimal`。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`
- `.hermes/`
- `.AstrBot-master/`
- `.teamclaw-main/`

---

## 3. 验证命令

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_business_service_order_task_models.py -q
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
./scripts/stophook.sh --backend
```

---

## 4. 合同确认

```text
Agent 签名: Codex
日期: 2026-05-24
```
