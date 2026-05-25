# TASK_CONTRACT: Session4C_RAG_ENGINE_API

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Task: `tasks/v2.0-foundation-tasks.md` → 任务 4.1、4.2、4.3
> 生成时间：2026-05-23

---

## 1. 目标

实现 RAG 引擎核心、文档处理服务、知识库管理 API，为 AI 企服知识助手提供可检索的知识底座。

## 2. 完成条件

### 2.1 功能验收

- [x] RAG 引擎支持文档索引、BM25 关键词检索、向量/语义检索占位或 Chroma 检索、RRF 融合排序。
- [x] 文档处理服务支持 `.txt`、`.md`、`.csv` 文本提取、512 token/字符近似分块、overlap 64。
- [x] 知识库 API 支持 CRUD。
- [x] 文档 API 支持上传、列表、删除，并将文档内容索引到 RAG 引擎。
- [x] 检索 API 可按 query 返回命中结果和 score/source/chunk 信息。

### 2.2 测试门禁

- [x] 后端测试全部通过。
- [x] 至少 8 条测试覆盖 RAG 索引/检索/RRF、文档分块、知识库 CRUD、文档上传列表、检索 API。
- [x] StopHook `--full` 通过。

### 2.3 截图验证（前端任务适用）

- [x] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [x] 无 `TODO`/`FIXME`/`print()` 残留。
- [x] 所有公共函数含类型注解。
- [x] 无 `except: pass` 裸捕获。

### 2.5 不允许修改的文件

- `spec-driven-dev/CONSTITUTION.md`
- `old/`
- `.hermes/`
- `.AstrBot-master/`
- `.teamclaw-main/`

## 3. 验证命令

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/ -q
./scripts/stophook.sh --full
```

## 4. 合同确认

```text
Agent 签名: Codex
日期: 2026-05-23
```
