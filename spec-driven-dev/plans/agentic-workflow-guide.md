# Agentic Engineering Session 工作流指南

> 独立于 `execution-order-schedule.md`，避免主文档膨胀。
> 本文件定义 Agent（Claude Code）在每 Session 开发中的增强工作流。
> 版本：v1.0 | 生成日期：2026-05-22

---

## 1. 总览

本文档包含 4 项 Agent 工作流增强机制：

| # | 机制 | 适用时机 |
|---|------|---------|
| 1 | Session 启动协议 | 每个 Session 开始时 |
| 2 | TASK_CONTRACT 机制 | Session 开始前创建 |
| 3 | StopHook 完成前自检 | Session 结束前 |
| 4 | Compaction 保护策略 | 上下文压缩后 |
| 5 | 一个合同 = 一个 Session | Session 粒度规划 |
| 6 | Rules / Skills 定期清理（Anti-rot） | 每 Phase 完成后 |
| 7 | 研究与执行严格分离 | 遇到不确定决策时 |

---

## 2. Session 启动协议

每个 Session 启动时必须按以下顺序执行：

```
Step 1: Compaction 恢复后 → 重新读取当前 Session 的任务合同
Step 2: 读取 blockers.md（如存在）
Step 3: 检查是否满足继续执行条件
Step 4: 开始执行
```

> **关键认知**：Agent 在 compaction（上下文压缩）后丢失细粒度状态，必须通过重新读取合同和 blockers.md 恢复任务上下文。

---

## 3. TASK_CONTRACT 机制

每个 Session 对应的 task 在执行前必须创建合同文件：

```bash
# 从模板生成当前 Session 的合同
# 模板位置: .harness/templates/TASK_CONTRACT.template.md
# 生成位置: spec-driven-dev/contracts/{SESSION_ID}_CONTRACT.md
```

合同包含：
- 必须通过的测试清单（引用 tasks.md 中标注的测试计数）
- 必须截图验证的界面（前端 Session）
- 其他完成标准
- 不允许修改的文件列表

---

## 4. StopHook（完成前自检）

每个 Session 结束前，Agent 必须执行自动自检脚本。任何一项检查失败，不得退出当前 Session：

```bash
# 一键运行全部检查
./scripts/stophook.sh

# 或按层运行:
#   --backend  仅后端
#   --frontend 仅前端
#   --full     全部（默认）
```

StopHook 自动覆盖 4 道门禁：
1. **编译门禁** — Backend Python 导入检查 + Frontend `npm run build`
2. **质量门禁** — 无 `TODO`/`FIXME`/`print()` 残留
3. **测试门禁** — Backend `pytest` + Frontend `vitest`
4. **合同检查** — 验证 `spec-driven-dev/contracts/` 中最新的合同无未完成项

> 脚本位于 `scripts/stophook.sh`，返回非零退出码 = 有失败项。
>
> **截图验证**（仅前端 Session）：脚本不自动覆盖，Agent 需手动截图后请人工确认。

---

## 5. Compaction 保护策略

当 Agent 经历 compaction（上下文压缩）时，以下信息会丢失最大：

| 丢失信息 | 影响 | 恢复策略 |
|---------|------|---------|
| 当前任务的具体执行进度 | 高 | Session 启动时重新读取合同和 blockers.md |
| 局部变量的中间状态 | 高 | 重要中间结果写入 blockers.md 或合同附件 |
| 代码中的细粒度实现细节 | 中 | 重新读取关键代码文件 |
| 已执行的命令历史 | 低 | 通过验证门禁确认已完成状态 |

**核心规则**：CLAUDE.md 中嵌入 compaction 指引——指导 Agent 在每次 compaction 后优先重新读取任务计划和相关上下文文件。

---

## 6. 一个合同 = 一个 Session

**原则**：24 个原子任务各自对应一个独立的开发 Session，而非将多个任务合并到一个长 Session。

> 24 小时长 Session 不是最优的——它会强制把不相关合同的信息混入 context，造成膨胀。
> 更好的方式是：编排层按需创建新 Session 处理每个合同。

| 当前 Session | 建议拆分方式 | 拆分理由 |
|-------------|-------------|---------|
| Session 1C（6 任务） | 1a→Session 1C1, 1b→Session 1C2, 其余→Session 1C3-1C6 | 6 个不相关任务混在一起 |
| Session 2C（5 任务） | 每个任务独立 Session（2C1-2C5） | Hermes 集成风险高，需独立关注 |
| Session 3A（4 任务），3B（3 任务） | 保持，每个 Session 内任务有强依赖 | 串行依赖，拆开收益小 |
| Session 4A（3 任务并行）+ 4B（3 任务）+ 4C（3 任务） | 每个文件级子任务可独立 | 前端任务可高度并行 |

> 实际执行时，Session 0 决定本次执行窗口的粒度：可用 token 预算充足时可合并 2-3 个强相关任务，不足时严格按一个合同 = 一个 Session。

---

## 7. Rules / Skills 定期清理（Anti-rot）

Rules 和 Skills 会随时间积累，然后相互矛盾，或者 Agent 需要读 14 个文件才能开始编码。

**规则**：每完成一个 Phase 的 Review Session 后，运行清理检查：

```bash
echo "=== Rules/Skills 清理检查 ==="
echo "检查项:"
echo "  1. 是否有相互矛盾的规则？（例如：Rule A 说用 X，Rule B 说用 Y）"
echo "  2. 是否有与当前模型能力已经冲突的规则？（模型能力已提升，规则不再需要）"
echo "  3. Skills 是否仍然是对应任务的正确方式？（技术栈是否已变更）"
echo "  4. 是否有嵌套/冗余规则可以合并？"
echo "  5. 是否有文件超过 200 行需要拆分？"
```

**触发器**：
- 每完成一个 Phase → 执行清理检查
- 当 `.harness/rules/` 文件数 > 5 → 自动触发清理
- 当 Agent 执行任务前需要加载超过 4 个规则文件 → 需要合并

---

## 8. 研究与执行严格分离（Research vs Execution）

> "如果你自己也不确定该用什么方案，那就分两步。"

**触发条件**：如果在 Implementation Session 中出现以下任意情况，必须停止当前 Session，新开 Research Session：

- 需要选择技术方案（"用 Redis 还是内存缓存？"）
- 需要评估不同库的优劣（"用 httpx 还是 aiohttp？"）
- 设计文档中未涵盖的架构决策
- Spec 中未明确定义的接口契约

**Research Session 协议**：
1. 新对话（与 Implementation Session 角色分离）
2. 输出：对比分析 + 明确建议 + 理由
3. 不输出代码（除非 benchmark 验证）
4. 结论写入 `spec-driven-dev/research/{TOPIC}.md`
5. Research 完成后，回到 Implementation Session 时加载 research 结论文件

**Implementation Session 协议**：
1. 接到 Research 结论后，按推荐方案直接执行
2. 不重新评估备选方案（除非 Research 结论本身有矛盾）
3. 遇到未覆盖的细节 → 明确标注为"未覆盖决策"，记录到 blockers.md 供下个 Phase 处理

---

## 附录：变更记录

| 日期 | 版本 | 变更内容 |
|------|------|---------|
| 2026-05-22 | v1.0 | 从 `execution-order-schedule.md` §6 拆分独立 |
