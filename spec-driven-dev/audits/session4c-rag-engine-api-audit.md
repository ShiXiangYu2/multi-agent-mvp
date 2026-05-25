# 审计报告：Session4C RAG Engine API

> 审计日期：2026-05-24  
> 审计范围：backend / Foundation RAG 任务 4.1、4.2、4.3  
> 关联 Spec：`spec-driven-dev/specs/v2.0-foundation.md`  
> 关联任务：`spec-driven-dev/tasks/v2.0-foundation-tasks.md` -> 任务 4.1、4.2、4.3  
> 关联合同：`spec-driven-dev/contracts/Session4C_RAG_ENGINE_API_CONTRACT.md`  
> 关联宪法版本：`CONSTITUTION.md` v2.3  
> 代码版本：branch `main`，当前仓库无可解析 commit（`git rev-parse --short HEAD` 返回 `fatal: Needed a single revision`）  
> 说明：用户已明确要求不等待二次确认，本报告按 `.agents/skills/code-audit/SKILL.md` 流程直接完成审计。

---

## 审计结论

| 审计项 | 结果 | 说明 |
|--------|------|------|
| 宪法合规 | ⚠️ | 基本 API、鉴权、Chroma、RRF 成立；BM25 未按宪法/架构的 SQLite FTS5 持久化主路径实现 |
| Spec/Task 一致 | ⚠️ | 合同 4.1-4.3 的 MVP 主链路满足；与 F07 完整规格中的 BM25 持久化、20MB 上传限制仍有差距 |
| 代码质量 | ⚠️ | 阻断 0；警告 5；建议 3 |
| 安全检查 | ⚠️ | 未发现路径遍历、API key 泄露或鉴权绕过；存在上传大小未限制与响应暴露本地 `file_path` 的风险 |
| 测试有效性 | ⚠️ | 8 条专项测试不是空断言，覆盖主链路；缺少知识库删除同步、CSV、大小限制、鉴权失败、Chroma 重启持久化等回归断言 |
| **整体结论** | **有条件通过** | 无阻断级问题，可进入后续阶段；警告项应进入后续修复/技术债，且不能宣称已完成完整生产态 BM25 持久化索引 |

---

## 审计信息

| 项目 | 内容 |
|------|------|
| 审计范围 | Foundation RAG 任务 4.1 RAG 引擎核心、4.2 文档处理、4.3 知识库管理 API |
| 审计文件 | `backend/src/ai/rag_engine.py`, `backend/src/ai/document_processor.py`, `backend/src/services/knowledge_base_service.py`, `backend/src/api/v1/knowledge_bases.py`, `backend/src/api/main.py`, `backend/src/schemas/knowledge_base.py`, `backend/src/schemas/__init__.py`, `backend/tests/test_rag_engine_api.py`, `backend/pyproject.toml`, Session4C 合同与开发记录 |
| 依据文件 | `CONSTITUTION.md`, `specs/v2.0-foundation.md`, `tasks/v2.0-foundation-tasks.md`, `design/architecture-design.md` RAG 章节, `blockers.md` |
| 当前 blockers | `blockers.md` 中无活跃 blocker |
| 非审计范围 | 不修改实现代码、`blockers.md`、`AUDIT-TRACKER.md`；不审计前端知识库页或真实 Pipeline RAGRetrievalStage 接入 |

---

## 发现汇总

### 🔴 必须修复（0 项）

未发现阻断级安全问题、路径遍历、鉴权绕过、API key 明文泄露、核心 CRUD/query 完全不可用、或合同主链路明显夸大的问题。

### 🟡 建议修复（5 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/ai/rag_engine.py:172` | BM25 当前每次查询从 Chroma chunks 重新构造 `BM25Okapi`，没有实现宪法 §3.6 / Spec F07 / architecture §4.3 要求的 SQLite FTS5 持久化主路径、`BM25PersistenceManager`、JSON 序列化和启动异步加载。该实现满足合同中的“BM25 关键词检索”MVP 条件，但不等于完整持久化 BM25 索引。 | 后续补 SQLite FTS5/BM25PersistenceManager，或正式调整宪法/架构/任务措辞为“从 Chroma 持久 chunks 重建内存 BM25”。补重启后 BM25 索引恢复与大文档性能测试。 |
| 2 | `backend/src/schemas/knowledge_base.py:59` | `DocumentUploadRequest.content` 只有 `min_length=1`，服务层也只记录 `file_size_bytes`，未执行 F07/宪法上传约束中的最大 20MB 校验。认证用户可提交超大 JSON 文档导致内存、磁盘、Chroma 写入压力。 | 在 schema 或 service 层按 UTF-8 bytes 限制 `<= 20 * 1024 * 1024`，超限返回 `VALIDATION_ERROR`；补边界测试。 |
| 3 | `backend/src/ai/document_processor.py:57` | 文件落盘路径为 `data/files/{knowledge_base_id}/{sanitize_filename(filename)}`。同一知识库重复上传同名文件会覆盖前一个文件；两个 Document 记录会指向同一 `file_path`，删除其中一个会删除另一个仍引用的本地文件。 | 落盘路径加入 `document_id` 或生成唯一文件名，例如 `data/files/{kb_id}/{document_id}/{safe_filename}`；补同名上传/删除回归测试。 |
| 4 | `backend/src/schemas/knowledge_base.py:43` | `DocumentRead` 直接返回本地 `file_path`。这不是密钥泄露，但会把服务端数据目录结构暴露给 API 调用方和前端日志。 | API 响应改为返回 `storage_key`、文件名或下载 URL；保留 `file_path` 只在 ORM/内部 service 使用。 |
| 5 | `backend/tests/test_rag_engine_api.py:118` | 测试覆盖主链路，但尚未覆盖：知识库删除时 Chroma chunks 与本地文件同步删除、`.csv` 上传、无 token 返回 401、20MB 限制、同名文件覆盖、Chroma 重启后可检索、BM25 持久化/恢复。现有测试可能无法发现上述回归。 | 增加专项测试，至少补齐知识库删除同步、CSV、鉴权失败、大小限制和同名文件场景。 |

### 🔵 改进建议（3 项）

| # | 文件 | 问题 | 建议 |
|---|------|------|------|
| 1 | `backend/src/ai/rag_engine.py:46` | deterministic hash embedding 与开发记录一致，是合理 MVP 占位；但 `backend/pyproject.toml:31` 已把 `sentence-transformers` 放在 rag extras，代码未提供可配置切换点。 | 后续增加 embedding provider 接口，默认 deterministic/test provider，生产可配置 SentenceTransformer 或外部 embedding API。 |
| 2 | `backend/src/ai/rag_engine.py:172` | `_bm25_rank()` 保留 `score >= 0.0` 的结果；完全无关键词命中的文档也会进入 sparse rank，可能放大无关结果。 | 对 BM25 分数增加 `> 0` 过滤或最小阈值，并明确 dense fallback 策略。 |
| 3 | `backend/src/services/knowledge_base_service.py:107` | async API 路径中执行同步文件写入与同步 Chroma add/query，MVP 可接受；大文件或并发上传时可能阻塞 event loop。 | 后续把文件/Chroma 重操作移到线程池或后台任务，并为上传状态增加 `pending/indexing/ready/error` 的异步流程。 |

---

## 宪法合规审计

### §1.1 API 规范

- [x] API 路径版本化：`backend/src/main.py` 使用 `settings.api_v1_prefix` 统一挂载，知识库路由在 `/api/v1/knowledge-bases` 下。
- [x] FastAPI async：`backend/src/api/v1/knowledge_bases.py:39`、`:49`、`:61`、`:71`、`:83`、`:94`、`:105`、`:116`、`:128` 均为 `async def`。
- [x] Pydantic v2：请求/响应模型使用 `BaseModel`、`Field`、`ConfigDict(from_attributes=True)`。
- [x] 统一错误 envelope：知识库/文档不存在和上传校验错误通过 `PlatformException` -> `{"error": {"code": ..., "message": ..., "detail": ...}}` 返回。
- [x] 分页参数：列表接口使用 `page` / `page_size` 且有 `ge/le` 约束。

### §2.1 基础安全

- [x] 路由鉴权：`backend/src/api/v1/knowledge_bases.py:22` 通过 `dependencies=[Depends(verify_token)]` 保护整个 router。
- [~] 文件类型校验：`document_processor.py:9` 只允许 `.txt`、`.md`、`.csv`，本次合同范围成立；但 F07 完整规格中的 PDF/DOCX 未实现，且 content type 未与扩展名交叉校验。
- [ ] 文件大小校验：未实现最大 20MB 限制，见警告 2。
- [x] 路径遍历防护：文件名经 `sanitize_filename()` 只保留 `A-Za-z0-9._-`，且 `knowledge_base_id` 必须先存在于 DB；未发现用户可直接写出 `data/files/{kb_id}` 目录的路径遍历入口。

### §3.6 RAG 知识库

- [x] Chroma 主存储：`RAGEngine.__init__()` 使用 `chromadb.PersistentClient(path=...)` 和 `get_or_create_collection()`。
- [~] BM25 稀疏检索：`rank_bm25.BM25Okapi` 已使用，能执行关键词排序；但不是宪法/架构描述的 SQLite FTS5 持久化主路径。
- [x] RRF 融合：`rrf_fuse()` 使用 `1 / (k + rank)`，默认 `k=60`。
- [~] 默认嵌入模型：当前 deterministic hash embedding 是开发记录明确声明的无下载 MVP 占位；未夸大为 SentenceTransformer 生产 embedding。

---

## Spec / Task 一致性审计

| Spec / Task 要求 | 实际实现 | 结论 |
|------------------|----------|------|
| 任务 4.1：Chroma 集合创建 + 文档嵌入成功 | `RAGEngine` 创建 PersistentClient collection，`index_document()` 写入 documents/metadatas/embeddings | 一致 |
| 任务 4.1：BM25 关键词检索 + RRF 融合 | `_bm25_rank()` 使用 `BM25Okapi`，`search()` 调 dense + sparse 后 RRF | MVP 一致；持久化主路径缺失 |
| 任务 4.2：上传 `.txt/.pdf/.md` 或合同 `.txt/.md/.csv` -> 分块 -> 双索引 -> 命中 | 合同范围 `.txt/.md/.csv` 支持；JSON upload 后分块、Chroma index、query 可命中 | 合同一致；完整 F07 PDF/DOCX 不在本合同实现 |
| 分块策略 512 + overlap 64 | `chunk_text(text, chunk_size=512, overlap=64)`，字符近似分块；合同已写“token/字符近似” | 一致 |
| 任务 4.3：知识库 CRUD | create/list/get/update/delete 均实现 | 一致 |
| 任务 4.3：文档上传/列表/删除 | upload/list/delete endpoint 均实现，文档删除会调用 `rag_engine.delete_document()` 并 unlink 文件 | 一致；同名文件场景有风险 |
| 任务 4.3：query API | `POST /knowledge-bases/{id}/query` 返回 `document_id/chunk_index/source/content/score` | 一致 |
| 统一错误格式 | service 抛 `PlatformException`，由全局 handler 统一 envelope | 一致 |
| 鉴权 | 整个 router 依赖 `verify_token` | 一致 |

---

## 重点验证

### 1. RAG 引擎

- ✅ Chroma 持久化：`PersistentClient(path=str(self.persist_path))` 明确使用本地持久化目录。
- ✅ deterministic embedding：`embed_text()` 使用 SHA256 token hashing，开发记录明确写为“无外部模型下载的 MVP 检索”，没有把当前实现夸大为 SentenceTransformer 生产 embedding。
- ✅ BM25：`BM25Okapi` 已接入，能对 Chroma 中加载的 chunks 做关键词排序。
- ✅ RRF：默认 `k=60`，融合 dense/sparse rank list 后按 fused score 排序。
- ⚠️ BM25 持久化主路径缺失：未发现 SQLite FTS5 表、BM25PersistenceManager、JSON serialization 或启动时异步加载。

### 2. 文档处理

- ✅ 支持扩展名：`.txt`、`.md`、`.csv`。
- ✅ 分块策略：默认 512 字符近似 + overlap 64；`chunk_size <= overlap` 会抛 `ValueError`。
- ✅ 空白文本：`chunk_text()` 会返回空 chunks；由于 schema 只要求 `min_length=1`，纯空白内容可形成 `ready` 且 `chunk_count=0` 的文档，建议后续改为校验错误。
- ⚠️ 20MB 限制缺失，详见警告 2。

### 3. 知识库 API

- ✅ CRUD：`POST/GET/GET by id/PUT/DELETE /api/v1/knowledge-bases` 可用。
- ✅ 文档：`POST/GET/DELETE /api/v1/knowledge-bases/{id}/documents` 可用。
- ✅ Query：`POST /api/v1/knowledge-bases/{id}/query` 可用，响应包含 `score/source/chunk` 信息。
- ✅ 鉴权：router 级 Bearer token dependency 覆盖所有端点。
- ✅ 统一错误：missing KB、missing document、unsupported extension 返回 platform envelope。

### 4. 删除同步

- ✅ 文档删除：`KnowledgeBaseService.delete_document()` 先删 Chroma chunks，再 unlink 本地文件，最后删 DB 记录。
- ✅ 知识库删除：`delete_knowledge_base()` 遍历该 KB documents，逐个删 Chroma chunks 和本地文件，再删 KB；ORM cascade 会删除 document 记录。
- ⚠️ 测试未覆盖知识库删除后的 Chroma/file 同步；同名文件覆盖会破坏本地文件引用一致性。

### 5. 测试真实性

`backend/tests/test_rag_engine_api.py` 共 8 条，包含真实断言：

- `test_chunk_text_uses_overlap` 检查 overlap 行为。
- `test_rrf_fuse_combines_ranked_lists` 检查重复出现在多路 rank 的结果获得更高分。
- `test_rag_engine_indexes_and_retrieves_chunks` 检查 index 后 query 命中目标内容。
- `test_knowledge_base_crud_flow` 覆盖 CRUD 和 missing KB error envelope。
- `test_document_upload_indexes_and_lists_document` 覆盖上传、ready 状态、chunk_count、本地文件存在、列表。
- `test_query_api_returns_indexed_hits` 覆盖 query endpoint 命中内容。
- `test_document_delete_removes_document_from_query_results` 覆盖文档删除后 query 为空。
- `test_document_upload_rejects_unsupported_extension` 覆盖扩展名拒绝和错误码。

残余误判风险见警告 5。

---

## 安全专项审计

| 检查项 | 结果 |
|--------|------|
| 鉴权保护 | ✅ router 级 `Depends(verify_token)` |
| API key / token 泄露 | ✅ 本范围未处理/返回密钥字段 |
| 路径遍历 | ✅ 文件名 sanitization + KB id DB 存在性校验，未发现直接穿越写入 |
| 明文泄露 | ⚠️ `DocumentRead.file_path` 暴露服务端本地路径，建议改为内部字段 |
| 文件类型 | ✅ 合同范围 `.txt/.md/.csv` 有扩展名校验 |
| 文件大小 | ⚠️ 未限制 20MB |
| 错误信息 | ✅ `PlatformException` 统一 envelope；未见栈追踪或 SQL 信息返回 |

---

## 验证命令与结果

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/test_rag_engine_api.py -q
# 8 passed, 43 warnings in 1.68s
```

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
# 55 passed, 43 warnings in 2.28s
```

```bash
./scripts/stophook.sh --full
# Backend 编译通过
# Frontend 构建通过
# 质量门禁通过（无 TODO/FIXME/print()）
# Backend tests: 55 passed, 43 warnings
# 合同所有项目已标记完成
# StopHook 全部通过
```

```bash
PYTHONPATH=backend backend/.venv/bin/python -c "... Chroma restart check ..."
# chroma restart search ok
```

说明：pytest/StopHook 中 43 个 warnings 来自 Chroma 依赖内部 Pydantic 2.11 deprecation warning；额外 Chroma 重启检查中出现非致命 telemetry warning，命令退出码为 0。

---

## 最终结论

Session4C RAG Engine API 审计结论为 **有条件通过**。当前实现满足合同定义的 MVP 主链路：Chroma 持久化索引、BM25 关键词检索、RRF 融合、`.txt/.md/.csv` 文档处理、知识库 CRUD、文档上传/列表/删除、query API、统一错误格式和鉴权均成立。

本次未发现阻断级安全问题或合同主链路夸大。但 BM25 未实现宪法/架构写明的 SQLite FTS5 持久化主路径，上传大小缺少 20MB 限制，同名文件会覆盖本地文件，API 暴露 `file_path`，测试也缺少若干关键边界。建议进入下一阶段时保留这些警告，不要把 Session4C 描述为完整生产态 RAG，只能描述为 Foundation MVP RAG API 已可用。
