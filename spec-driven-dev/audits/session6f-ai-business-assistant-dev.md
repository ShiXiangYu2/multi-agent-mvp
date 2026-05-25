# 开发记录：Session6F AI 企服知识助手 API

> 日期：2026-05-25  
> 关联任务：`tasks/v2.2-business-service-ai-saas-tasks.md` -> 任务 2.5  
> 关联合同：`contracts/session6f-ai-business-assistant_CONTRACT.md`

## 完成内容

- 新增 `backend/src/schemas/ai_assistant.py`
  - 定义知识助手查询请求、来源引用和响应 schema。
- 扩展 `backend/src/ai/business_service_prompts.py`
  - 新增知识助手 prompt/policy 版本。
  - 明确 AI 只回答已索引知识，不输出税务/法律最终结论或审批承诺。
- 新增 `backend/src/services/ai_assistant_service.py`
  - 支持按 `knowledge_base_ids` 限定检索范围。
  - 未指定知识库时检索全部知识库。
  - 基于 RAG 结果组装带 `[1]` 和 `[来源: 文档名 第N段]` 的回答。
  - 无相关命中时返回低置信度响应，不编造答案。
  - 响应 metadata 记录 prompt 版本、检索模式、AI 边界和人工确认要求。
- 新增 `backend/src/api/v1/ai_assistant.py`
  - `POST /api/v1/ai-assistant/query`
  - 路由已注册到 `backend/src/api/main.py`。
- 新增 `backend/tests/test_ai_business_assistant_api.py`
  - 覆盖来源引用、限定知识库、无命中低置信度和错误 envelope。

## 验证记录

```bash
backend/.venv/bin/python -c "import sys; sys.path.insert(0, 'backend'); import src"
# passed

backend/.venv/bin/python -m pytest backend/tests/test_ai_business_assistant_api.py -q
# 4 passed, 34 warnings

backend/.venv/bin/python -m pytest backend/tests/ -q
# 117 passed, 109 warnings
```

## 范围说明

- 本 session 未接入真实 LLM 调用，当前为基于 RAG 检索结果的可审计抽取式回答。
- 本 session 未修改已审计 ORM 模型字段。
- 本 session 未实现前端知识助手页面；该部分属于 v2.2 Phase 3。
- 109 个 warnings 来自 Chroma 依赖内部 Pydantic deprecation，不属于本次 AI 助手变更。
