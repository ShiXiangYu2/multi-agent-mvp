# TASK_CONTRACT: Session4C_FIX_RAG_BOUNDARIES

> 本文件定义任务的完成边界。Agent 不满足本合同所有条件不得终止 Session。
> 关联 Audit: `audits/session4c-rag-engine-api-audit.md`
> 生成时间：2026-05-24

---

## 1. 目标

修复 RAG 审计中可快速闭环的边界与安全问题：上传大小限制、同名文件覆盖、绝对路径暴露和测试覆盖缺口。

## 2. 完成条件

### 2.1 功能验收

- [ ] 文档上传按 UTF-8 bytes 限制最大 20MB，超限返回 `VALIDATION_ERROR`。
- [ ] 同一知识库重复上传同名文件不会覆盖已有文档文件。
- [ ] `DocumentRead.file_path` 返回相对 storage key，不暴露服务器绝对路径。
- [ ] 删除文档或知识库时同步删除 Chroma chunks 和本地文件。
- [ ] `.csv` 上传可索引并检索命中。

### 2.2 测试门禁

- [ ] 后端测试全部通过。
- [ ] 新增/更新测试覆盖大小限制、同名上传、知识库删除同步、CSV 上传、鉴权失败。
- [ ] StopHook `--full` 通过。

### 2.3 截图验证（前端任务适用）

- [ ] 本 Session 不涉及前端截图。

### 2.4 质量门禁

- [ ] 无 `TODO`/`FIXME`/`print()` 残留。
- [ ] 所有公共函数含类型注解。
- [ ] 无 `except: pass` 裸捕获。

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
日期: 2026-05-24
```
