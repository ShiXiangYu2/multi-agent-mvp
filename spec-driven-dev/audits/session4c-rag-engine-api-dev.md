# 开发记录：Session4C RAG Engine API

> 日期：2026-05-24
> 关联合同：`contracts/Session4C_RAG_ENGINE_API_CONTRACT.md`
> 关联任务：`tasks/v2.0-foundation-tasks.md` → 任务 4.1、4.2、4.3

## 实现范围

- 安装并验证 RAG 依赖：
  - `chromadb`
  - `rank-bm25`
  - `sentence-transformers`
- 新增 `backend/src/ai/rag_engine.py`：
  - Chroma `PersistentClient` 持久化索引。
  - 本地确定性 embedding，避免测试或本地开发时下载外部模型。
  - BM25 稀疏检索、Chroma 向量检索和 RRF 融合排序。
- 新增 `backend/src/ai/document_processor.py`：
  - 支持 `.txt`、`.md`、`.csv`。
  - 512 字符近似分块，overlap 64。
  - 文档内容落盘到 `settings.data_dir/files/{knowledge_base_id}`。
- 新增 `backend/src/services/knowledge_base_service.py` 与 `backend/src/api/v1/knowledge_bases.py`：
  - 知识库 CRUD。
  - JSON 文档上传、列表、删除。
  - 检索 API 返回 `document_id/chunk_index/source/content/score`。
- 新增 `backend/tests/test_rag_engine_api.py`，覆盖 RAG 与 API 主链路。

## 范围说明

- 当前文档上传使用 JSON payload（`filename/content/content_type`），未引入 multipart 表单上传；前端上传阶段可再扩展。
- 当前 embedding 为本地确定性哈希向量，用于无外部模型下载的 MVP 检索；后续可替换为 SentenceTransformer embedding。
- Chroma 依赖内部会产生 Pydantic 2.11 deprecation warnings，不影响测试结果。

## 验证

```bash
backend/.venv/bin/python -c "import chromadb, rank_bm25, sentence_transformers; print('rag deps ok')"
# rag deps ok

PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_rag_engine_api.py -q
# 8 passed

PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 55 passed, 43 warnings

./scripts/stophook.sh --full
# Backend import OK
# Frontend build OK
# Quality gate OK
# Backend tests: 55 passed
# Contract completed
```

## 结论

Session4C 开发完成。建议开启独立 code-audit 复审后，再将 `RAG 引擎` 标记为通过并进入前端 UI 阶段。
