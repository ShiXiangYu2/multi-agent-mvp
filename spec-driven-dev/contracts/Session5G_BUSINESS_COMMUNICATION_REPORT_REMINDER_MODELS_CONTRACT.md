# TASK_CONTRACT: Session5G_BUSINESS_COMMUNICATION_REPORT_REMINDER_MODELS

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 1.5
> 生成时间：2026-05-24

---

## 1. 目标

实现 v2.2 企服业务主线的沟通记录、财务/交付报告与提醒 ORM 模型，为后续客户跟进、报告中心和提醒服务提供数据基础。

## 2. 完成条件

### 2.1 功能验收

- [x] `CommunicationLog` / `FinancialReport` / `Reminder` 可从 `src.models` 导入。
- [x] 沟通记录可关联客户企业、可选工单和可选联系人，并表达沟通渠道、方向、内容、AI 草稿和跟进动作。
- [x] 财务/交付报告可关联客户企业和可选工单，并表达报告周期、报告类型、状态、摘要、附件和人工确认状态。
- [x] 提醒可关联客户企业和可选工单，并表达到期、续费、补材料三类提醒。
- [x] 提醒状态可表达待处理、已发送、已完成、已忽略和已取消。
- [x] 客户企业或工单删除时可级联删除沟通、报告和提醒记录。

### 2.2 测试门禁

- [x] 新增至少 3 条任务 1.5 专项测试并全部通过。
- [x] 后端测试全部通过。
- [x] StopHook `--backend` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。
- [x] 金额字段使用 `int` 分，不使用 `float` / `Decimal`。
- [x] AI 生成报告或沟通内容必须保留人工确认状态，不作为最终结论。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`
- `.hermes/`
- `.AstrBot-master/`
- `.teamclaw-main/`

---

## 3. 验证命令

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_business_communication_report_reminder_models.py -q
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
./scripts/stophook.sh --backend
```

---

## 4. 合同确认

```text
Agent 签名: Codex
日期: 2026-05-24
```
