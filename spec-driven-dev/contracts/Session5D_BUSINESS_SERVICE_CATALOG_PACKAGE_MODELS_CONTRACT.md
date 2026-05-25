# TASK_CONTRACT: Session5D_BUSINESS_SERVICE_CATALOG_PACKAGE_MODELS

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.2-business-service-ai-saas-tasks.md` → 任务 1.2
> 生成时间：2026-05-24

---

## 1. 目标

实现 v2.2 企服业务主线的服务目录与服务套餐 ORM 模型，为后续服务工单、材料清单和服务目录 API 提供数据基础。

## 2. 完成条件

### 2.1 功能验收

- [x] `ServiceCatalog` / `ServicePackage` 可从 `src.models` 导入。
- [x] 服务目录支持工商注册、代理记账报税、资质许可证办理、知识产权与法律咨询、企业变更与注销 5 类服务。
- [x] 服务目录可配置服务优先级、地区范围、材料模板和任务节点模板。
- [x] 服务套餐可配置价格、计费周期、服务周期、包含项和商业化限制。
- [x] 服务目录与服务套餐一对多关系可表达，并支持级联删除套餐。

### 2.2 测试门禁

- [x] 新增至少 3 条任务 1.2 专项测试并全部通过。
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
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_business_service_catalog_package_models.py -q
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
./scripts/stophook.sh --backend
```

---

## 4. 合同确认

```text
Agent 签名: Codex
日期: 2026-05-24
```
