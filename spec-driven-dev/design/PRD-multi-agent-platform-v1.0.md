# PRD: 多 Agent 数字专员协作平台 v2.0

> **文档状态**：已修订（v2.1 改进版） | **版本**：v2.1 | **产品类型**：AI Native
> **核心变更**：深度集成 Hermes Agent v0.14 (Nous Research) 作为数字专员运行时引擎，支持多通道接入（飞书/钉钉/企微/Slack/Telegram），ACP 协议驱动工作流编排。**v2.1 新增**：AI 任务翻译过程、A/B 测试方案、置信度阈值 UX、数据标注策略、红队测试/偏见审计、功能级流程图、API 示例、里程碑时间预估。**v2.2 方向补充**：对外产品收敛为中小微企业服务协同 AI SaaS，Agent 作为内部执行引擎，详见 [specs/v2.2-business-service-ai-saas.md](../specs/v2.2-business-service-ai-saas.md) | **创建日期**：2026-05-20 | **最后修订**：2026-05-23 | **作者**：AI PM

---

## 目录

### Part 1: 产品定义篇
- [00 精益画布](#00-精益画布)
- [01 项目概述](#01-项目概述)
- [02-AI AI 需求定义](#02-ai-ai-需求定义)
- [02 市场分析](#02-市场分析)
- [03 需求列表](#03-需求列表)

### Part 2: 体验篇
- [04 信息架构](#04-信息架构)
- [05 用户流程](#05-用户流程)
- [06 原型设计](#06-原型设计)
- [07 UI 设计规范](#07-ui-设计规范)

### Part 3: 功能篇
- [08 功能规格](#08-功能规格)
- [09 数据模型](#09-数据模型)

### Part 4: 技术篇
- [10 技术方案](#10-技术方案)
- [10-AI 模型评估方案](#10-ai-模型评估方案)
- [10.6 Hermes Agent 运行时架构说明](#106-hermes-agent-运行时架构说明)
- [11 非功能需求](#11-非功能需求)

### Part 5: 质量篇
- [12 测试方案](#12-测试方案)
- [13 数据埋点](#13-数据埋点)

### Part 6: 运营篇
- [14 运营方案](#14-运营方案)

### Part 7: 管理篇
- [15 项目计划](#15-项目计划)

---

## Part 1: 产品定义篇

---

## 00 精益画布

| 模块 | 内容 |
|------|------|
| **问题** | 中小企业想用 AI 但缺技术团队；现有方案要么太技术（AutoGen/CrewAI 需写代码）、要么太贵（SaaS 按座收费）、要么无法私有化（数据安全顾虑） |
| **目标用户** | 20-500 人中小企业业务团队；有 IT 运维能力但无 AI 开发能力的企业 |
| **解决方案** | 零代码 Agent 创建 + 拖拽 DAG 可视化编排 + 内置 RAG 知识库 + Ollama 私有化 LLM 接入 |
| **独特价值主张** | "5 分钟从 Docker 启动到第一个 AI 专员上岗"——面向中小企业的 AI 数字员工中控台 |
| **渠道** | 行业合作伙伴（系统集成商/咨询公司）为主；GitHub 开源社区引流为辅 |
| **收入来源** | SaaS 订阅（按 Agent 数量/调用量）+ 私有化 License（按节点/企业规模）双模式 |
| **关键指标** | 启动到首个 Agent < 5 分钟、Agent 质量评分 > 80%、检索延迟 < 2s、单机 5-10 并发用户 |
| **竞争壁垒** | 零代码体验 + 私有化部署 + 内置工作流引擎的独特三者组合，填补 AutoGen（太技术）和企业 Chatbot（太简单）之间的 gap |
| **成本结构** | LLM 推理成本（按 Token）+ 基础设施（Docker 主机）+ 研发人力 |

---

## 01 项目概述

### 1.1 产品背景

随着 LLM 技术的成熟，企业对于 AI 数字员工的需求从"有没有"转向"好不好用、能不能落地"。然而现有方案存在两大断层：

- **技术门槛断层**：AutoGen、CrewAI、LangGraph 等框架功能强大，但需要 Python 编程能力，业务团队无法直接使用
- **私有化部署断层**：主流 AI SaaS 产品数据需上云，金融、医疗、制造等对数据主权敏感的企业无法接受

多 Agent 数字专员协作平台正是填补这一 gap 的产品——让业务人员像搭乐高一样配置 AI 专员，像画流程图一样编排协作流程，同时保证全量数据不出企业内网。

### 1.2 产品定位

> 面向中小型企业的 **"AI 数字员工中控台"**——零代码配置角色化 AI 专员，拖拽编排多 Agent 协作工作流，一站式管理企业 AI 数字员工。

### 1.3 产品概述

多 Agent 数字专员协作平台是一个轻量化、可私有化部署的平台，让业务团队通过可视化界面配置角色化 AI 数字专员（销售、客服、数据分析、合同处理等），通过拖拽式 DAG 流水线编排多 Agent 协作工作流，一站式管理企业 AI 数字员工。

### 1.4 目标用户

| 用户角色 | 核心痛点 | 使用场景 |
|----------|----------|----------|
| 销售主管 | 客户咨询量增长，人工响应不及时 | 创建"销售专员"AI 数字员工，配置产品知识库和话术模板，自动响应客户咨询 |
| 运营经理 | 重复性流程占用大量人力 | 编排"客户投诉处理"自动化流程，按条件分支自动或人工处理 |
| IT 管理员 | 需要私有化部署，数据不出内网 | 一条 Docker Compose 命令部署平台，接入企业自有 LLM 模型 |
| 业务人员 | 想用 AI 辅助但不会编程 | 上传公司产品文档到知识库，让 AI 专员自动检索回答 |

### 1.5 用户画像

| 画像 | 姓名 | 背景 | 痛点 | 目标 |
|------|------|------|------|------|
| 销售主管 | 张经理 | 制造企业销售总监，团队 15 人，客户咨询量大 | 产品咨询重复率高，销售团队 60% 时间在回答标准问题 | 用 AI 处理 80% 标准咨询，销售聚焦高价值客户 |
| 运营经理 | 李运营 | 电商公司运营经理，负责客服团队管理 | 客诉处理要跨部门协作，流程长且标准化程度低 | 实现客诉自动化分类和初步处理 |
| IT 管理员 | 王 IT | 中型企业 IT 主管，能维护 Docker 但不会 AI | 业务部门天天催 AI 工具，但 SaaS 方案数据安全不放心 | 能一键部署在内部服务器，数据完全内网闭环 |
| 业务专员 | 赵专员 | 合同审核专员，日处理 50+ 合同 | 合同条款审核耗时、重复性高 | 上传合同模板让 AI 辅助审核 |

### 1.6 用户故事

| ID | 用户故事 | 优先级 | 对应 AC |
|----|----------|--------|---------|
| US1 | 作为销售主管，我希望能创建一个"销售专员"数字员工，配置其产品知识库和话术模板，当客户咨询时自动响应，并在需要技术支持时转给技术专员 | P0 | AC1, AC3 |
| US2 | 作为运营经理，我希望能通过拖拽方式编排一个"客户投诉处理"流程：客服专员接待→分析问题严重性→严重则转人工经理审批→不严重则自动生成解决方案 | P0 | AC2, AC3 |
| US3 | 作为 IT 管理员，我希望能通过一条 Docker Compose 命令部署整个平台到公司内网服务器，并接入公司自有的 LLM 模型 | P0 | AC4, AC5 |
| US4 | 作为业务人员，我希望能上传公司产品文档到知识库，让数字专员在回答问题时自动检索相关信息 | P0 | AC3 |

### 1.7 产品价值主张（电梯演讲）

> "你有没有遇到过这种情况——业务部门天天催着要用 AI，但市面上的方案要么太技术（要写代码），要么数据得上云不安全？
>
> 我们的多 Agent 平台让业务人员像搭乐高一样配置 AI 专员，像画流程图一样编排协作流程。
>
> 一条 Docker Compose 命令部署到你内网服务器，5 分钟后就能创建第一个 AI 专员上岗工作。
>
> 接入你们自己的 LLM 模型，全量数据不出企业内网。
>
> 我们是国内首个面向中小企业的零代码多 Agent 协作平台。"

### 1.8 产品方向补充（企服服务协同 AI SaaS 版）

当前项目的对外主线已收敛为中小微企业服务协同 AI SaaS。多 Agent 能力继续保留，但只作为内部执行引擎和智能助理，不再作为面向客户的主卖点。

**对外对象**：
- 中小微企业老板
- 初创公司行政 / 财务对接人
- 工商注册、代账、资质、知识产权等企服团队
- 长期合作伙伴和实施顾问

**核心场景**：
- 工商注册：核名、地址、材料、执照进度
- 代理记账报税：票据归集、月报、报税准备、税务提醒
- 资质许可证：材料清单、审批节点、到期提醒
- 知识产权与法律咨询：商标 / 专利资料收集、风险提示
- 企业变更与注销：变更事项、疑难注销、后续材料跟进

**产品原则**：
- AI 先做材料清单、预审、摘要、提醒和知识问答
- 涉及税务、法律、付款、政府系统提交和对外承诺的动作必须人工确认
- 内部提效、客户门户、伙伴白标和长期服务费优先于一次性工具售卖

**Agent 的角色**：
- 不作为对外主卖点
- 作为内部执行引擎与智能助理
- 为材料预审、工单分流、知识检索、月报解释和客户沟通初稿提供能力

---

## 02-AI AI 需求定义

### 2-AI.1 AI 产品类型识别

| 维度 | 判定 |
|------|------|
| **类型** | **AI Native**——无 AI 则产品不存在 |
| 判断依据 | 去掉"AI/Agent"后产品无价值，核心能力完全依赖 LLM |
| 设计哲学 | 先发布，再发现；需处理 AI 的不确定性 |

### 2-AI.2 AI 核心任务定义

| AI 任务 | 描述 | Hermes 实现方式 | 对应功能模块 |
|---------|------|----------------|-------------|
| **角色化对话** | 每个 Agent 有特定的角色设定（System Prompt），基于绑定知识库回答用户问题，对话风格和边界由角色定义 | 每个数字专员 = 独立 AIAgent 实例，role_description 映射到 Hermes 系统提示的 identity 层 | Agent 创建、对话交互 |
| **工具调用与执行** | Agent 可根据角色配置调用工具（搜索、读文档、查数据库等），扩展现有能力边界 | 通过 Hermes ToolRegistry + toolset_profile 控制每个专员可用的工具集，支持顺序/并发执行 | 工具配置、工具执行 |
| **工作流编排执行** | 按 DAG 流水线定义，顺序/并行/条件执行各 Agent 节点，节点间传递上下文数据 | 通过 Hermes ACP 协议实现 Agent 间通信：ACP Session 创建 → 消息传递 → 上下文传递 → Session 回收 | 工作流引擎 |
| **多通道对话** | 用户可通过 Web UI、飞书、钉钉、企微、Slack、Telegram 等多个渠道与数字专员对话 | 通过 Hermes Gateway（共享实例）接收各平台消息，按路由策略分发到对应 AIAgent 实例 | 多通道接入 |
| **文档理解与 RAG 检索** | 用户上传的文档经切片→向量化→存储，Agent 执行时检索最相关片段作为上下文 | 检索结果通过 `system_message` 参数注入 AIAgent 运行时的 volatile 提示层 | 知识库管理 |
| **跨 Agent 委派** | Agent 可将复杂子任务委派给其他 Agent，或咨询其他领域的专员 | Hermes `delegate_task` 工具 + ACP Session Forking 实现子 Agent 创建 → 任务执行 → 结果汇总 | 智能路由 |

### 2-AI.2b 用户场景 → AI 任务翻译过程

本节展示从用户场景到 AI 任务的完整翻译链路，确保每个 AI 任务都有清晰的场景来源、输入输出定义和质量标准。

| 用户场景 | AI 任务 | 输入 → 输出 | 质量指标 | 示例对话 |
|----------|---------|------------|----------|----------|
| 销售专员收到客户关于产品规格的咨询，需要从产品知识库中找到准确信息并回答 | RAG 检索 + 角色化对话 | 用户问题 + 知识库文档 → 检索结果 Top-3 → 角色化回复 | 检索召回率 > 85%, 回复相关性 > 85%, 幻觉率 < 5% | Q: "A 产品的最大负载是多少？" → 检索产品规格文档 → "A 产品最大负载为 1000kg，这是产品规格书第 3 页的数据" |
| 运营经理需要从 100 条客户投诉中自动识别紧急投诉并优先处理 | 文本分类 + 优先级路由 | 投诉内容(1-2000字) → {紧急, 一般, 简单} + 处理路径 | 分类准确率 > 90%, 处理时效 < 30s | 输入："合同已签3天仍未发货，客户要投诉" → 分类：紧急 → 路由至人工审批节点 |
| 技术支持 Agent 遇到超出自身知识范围的问题，需要委派给其他领域专员 | 跨 Agent 委派 | 用户问题 + Agent 能力矩阵 → 目标 Agent + 上下文传递 | 委派准确率 > 85%, 转交上下文完整性 100% | Q: "这个合同条款有法律风险吗？" → 销售 Agent 委派给合同 Agent |
| 客户咨询通过飞书/钉钉等 IM 平台发送，需要统一路由到对应 Agent | 多通道消息路由 | 平台消息 + 通道绑定配置 → Agent 实例 → 回复 → 平台消息 | 消息路由正确率 > 99%, 端到端延迟 < 3s | 飞书群内 @销售专员 → 网关识别 → 路由到销售 Agent → 回复发回飞书 |

#### I/O Schema 定义

为每个核心 AI 任务定义精确的输入输出格式：

```yaml
# 任务 1: 投诉严重程度分类
task: complaint_classification
input:
  message:
    type: string
    length: 1-2000        # 用户投诉内容长度
    language: zh-CN
  metadata:
    user_tier: string?     # 用户等级（可选）
    order_count: int?      # 历史订单数（可选）
output:
  severity:
    type: enum
    values: [high, medium, low]
  category:
    type: string[]
    desc: 投诉类别标签
  confidence:
    type: float
    range: 0-1
    desc: 分类置信度
  escalation:
    type: bool
    desc: 是否需要转人工

# 任务 2: RAG 检索生成
task: rag_retrieval_generation
input:
  query:
    type: string
    length: 1-500
  knowledge_base_id:
    type: string
    desc: 目标知识库 ID
  role_prompt:
    type: string
    desc: Agent 角色设定
output:
  answer:
    type: string
    desc: 生成的回复
  citations:
    type: array
    items:
      doc_name: string
      paragraph: string
      relevance_score: float
  confidence:
    type: float
    range: 0-1
  need_escalation:
    type: bool
```

#### AI 任务与功能模块双向追溯

| 功能模块 | 依赖的 AI 任务 | 无 AI 时的降级方案 |
|----------|---------------|-------------------|
| Agent 对话 (F04) | 角色化对话、RAG 检索 | 仅返回知识库原文，无对话能力，显示静态 FAQ |
| 条件分支 (F07) | LLM 条件判断 | 默认走 else 分支，手动配置固定路由 |
| 文档上传 (F12) | 文档理解与切片 | 仅支持纯文本格式（.txt），不支持 PDF/DOCX |
| 跨 Agent 路由 (F08) | 跨 Agent 委派 | 固定路由表，手动配置目标 Agent |
| 多通道接入 (F32) | 多通道消息路由 | 仅支持 Web UI 通道 |

### 2-AI.3 行为边界定义

| 边界维度 | 定义 |
|----------|------|
| **确定的情况** | Agent 基于绑定的知识库和角色设定，自信地回答用户问题 |
| **不确定的情况** | 置信度低于阈值（内部 0.6）时，自动转接给其他 Agent 或触发人工审批节点 |
| **拒绝回答的情况** | 明显超出角色范围（如让销售 Agent 写代码）、涉政/涉黄/涉暴内容 |
| **需要人工介入** | 置信度低、用户明确要求转人工、工作流中预设了人工审批节点 |
| **置信度机制** | 内部记录置信度分数(0-1)，用于路由决策和转人工判断 |

#### 置信度阈值与边缘 UX 详细定义

| 置信度范围 | 系统行为 | 用户侧表现 |
|-----------|----------|-----------|
| ≥ 0.8 | 自信回复，直接展示答案 | 正常显示完整回复 + 引用来源，无特殊标记 |
| 0.6 ~ 0.8 | 回复并附加"不确定性提示" | 回复末尾添加灰色提示条："以上信息仅供参考，建议您核实关键数据" |
| 0.4 ~ 0.6 | 回复 + 建议用户自行核实关键信息 | 回复加上黄色提示条："我可参考的把握度有限，建议咨询相关专家确认" + 底部展示转人工按钮 |
| < 0.4 | 不直接回复，主动建议转其他渠道 | 红色提示条："这个问题我无法准确回答，已为你转接相关专员" + 自动触发转接流程 |

| 边缘场景 | 处理方式 | 前端表现 |
|----------|----------|----------|
| 置信度恰在阈值边缘（如 0.59 vs 0.61） | 为避免抖动，引入 0.55-0.65 滞后区间：从"高→低"跨越时在 0.55 切换，从"低→高"跨越时在 0.65 切换 | 用户不会感知到频繁的"确定↔不确定"切换 |
| 转人工但客服不在线 | 进入排队队列，Agent 先回复"已记录您的问题，专员上线后会第一时间处理" | 显示排队状态横幅 + 预计等待时间（基于队列长度估算） |
| 转人工排队中用户发新消息 | 附加到现有工单，不重复排队 | 消息显示"已添加到您的工单 #XXX" |
| 连续 N 次转人工（同一会话） | 第 3 次起直接转人工，跳过低置信度判断逻辑 | 用户无感知（后端自动标记） |
| Agent 同时收到文本+图片输入 | 图片用视觉模型分析，图文置信度分别计算，取较低值作为综合置信度 | 回复中分别标注文本来源和图片分析来源 |

### 2-AI.4 成功标准三元组

> **基线说明**：以下"无 AI 基线"列记录当前无 AI 系统（人工处理 / 规则引擎 / 传统搜索）的表现水平，作为 AI 改进幅度的客观参照。基线数据来自行业报告及前期调研估算，正式基线应在试运行阶段采集。

| 指标类型 | 指标 | v1.0 目标值 | 无 AI 基线（参考） |
|----------|------|-------------|-------------------|
| **业务指标** | 从部署到首个 Agent 完成对话 | < 5 分钟 | N/A（新产品） |
| | Agent 质量用户评分 | > 80%（赞/踩比率） | N/A（无 AI 评分机制） |
| | 单机并发用户数 | 5-10 人 | N/A（新架构） |
| **模型指标** | 知识库检索延迟（p95） | < 2s | 传统搜索 3-5s（基于 Elasticsearch 调研） |
| | Agent 回复相关性（人工抽检） | > 85% | 传统关键词搜索相关性 ~60-70%（基于行业报告） |
| | 幻觉率（人工抽检） | < 5% | N/A（传统搜索无幻觉但有遗漏，遗漏率 ~30%） |
| **体验指标** | 用户满意度（CSAT） | > 4.0/5.0 | 人工客服 CSAT ~3.5/5.0（行业基准） |
| | 任务完成率 | > 80% | 人工处理完成率 ~65%（基于前期调研） |
| | 转人工率 | < 30% | 当前 100% 全人工处理 |

### 2-AI.5 数据要求

| 数据项 | 来源 | 量级 | 说明 |
|--------|------|------|------|
| Agent 模板配置 | 预置 + 用户自定义 | 初始 5 个模板 | 销售/客服/数据分析/合同处理/技术支持 |
| 知识库文档 | 用户上传 | 单个企业预计 10-500 份文档 | PDF/DOCX/TXT/MD/CSV |
| RAG 切片数据 | 文档处理后自动生成 | 每文档 10-200 个切片 | 切片大小 512 tokens，overlap 64 |
| 对话历史 | 用户与 Agent 交互生成 | 每会话 5-50 轮 | 存储为 JSON，用于审计和持续改进 |
| Agent 执行日志 | 系统自动记录 | 每次 Agent 调用一条记录 | 输入/输出/Token 用量/耗时/置信度 |
| 用户反馈 | 用户主动提交 | 预期 10-20% 会话有评分 | 赞/踩 + 可选文字反馈 |

---

## 02 市场分析

### 2.1 竞品分析

| 维度 | 本产品 | AutoGen (Microsoft) | CrewAI | Dify | 企业微信 AI 助手 |
|------|--------|-------------------|--------|------|----------------|
| **目标用户** | 业务人员（零代码） | AI 开发者 | AI 开发者 | 开发者+业务 | 企业微信用户 |
| **部署方式** | Docker Compose | Python 库 | Python 库 | Docker/SaaS | SaaS 仅 |
| **可视化编排** | ✅ 拖拽 DAG | ❌ 代码编排 | ❌ 代码编排 | ✅ 简易流程 | ❌ |
| **多 Agent 协作** | ✅ ACP 协议驱动 | ✅ 支持 | ✅ 支持 | ⚠️ 有限 | ❌ |
| **私有化部署** | ✅ 全量 | ⚠️ 需自建 | ⚠️ 需自建 | ✅ 支持 | ❌ |
| **内置 RAG** | ✅ 上传即用 | ❌ 需集成 | ❌ 需集成 | ✅ 支持 | ⚠️ 有限 |
| **零代码 Agent** | ✅ 是 | ❌ 否 | ❌ 否 | ⚠️ 半代码 | ✅ 是 |
| **多通道接入** | ✅ 飞书/钉钉/企微/Slack/Telegram/Email | ❌ 不支持 | ❌ 不支持 | ❌ 仅 Web | ✅ 仅企微 |
| **Agent 运行时** | ✅ Hermes Agent（成熟开源框架） | ⚠️ 自研 | ⚠️ 自研 | ⚠️ 自研 | ⚠️ 自研 |
| **人工审批节点** | ✅ 支持（ACP Permission） | ❌ 不支持 | ❌ 不支持 | ⚠️ 有限 | ❌ |

### 2.2 差异化定位

```
                   高灵活性
                       │
                   AutoGen ─── CrewAI
                       │
        ───────────────┼─────────────── 低易用性
                       │                 高易用性
              本产品 ───┤
                       │
                   Dify
                       │
                 企业微信 AI 助手
                       │
                   低灵活性
```

**差异化策略**：占据"高易用性 + 高灵活性"象限——零代码的同时保留多 Agent 协作的编排能力，这是现有竞品未能覆盖的空白地带。

### 2.3 SWOT 分析

| 优势 (Strengths) | 劣势 (Weaknesses) |
|-----------------|-------------------|
| 零代码 + 可视化编排的独特组合 | 品牌认知度为零 |
| 完全私有化部署，数据安全 | 开源生态不如 AutoGen/CrewAI |
| SaaS + 私有化双模式覆盖更广 | v1.0 功能深度有限 |
| Docker Compose 一键部署 | 无移动端支持 |

| 机会 (Opportunities) | 威胁 (Threats) |
|---------------------|----------------|
| 企业 AI 私有化需求爆发期 | 大厂（阿里/腾讯）可能快速跟进 |
| 中小企业 AI 应用市场快速增长 | 开源框架持续降低使用门槛 |
| 行业合规要求推动私有化需求 | LLM 模型能力差异影响用户体验 |

### 2.4 用户旅程地图

#### 场景：运营经理编排"客户投诉处理"流程

| 阶段 | 发现 | 部署 | 配置 | 编排 | 运行 | 优化 |
|------|------|------|------|------|------|------|
| **用户行为** | 朋友推荐/GitHub 看到 | 服务器上执行 docker compose up -d | 创建客服 Agent、配置知识库 | 拖拽编排投诉处理流程 | 发送测试投诉，观察执行 | 查看日志，调整流程 |
| **接触点** | GitHub README / 官网 | 终端 / Docker Desktop | Agent 创建页面 | 工作流画布 | 调试面板 | 日志页面 |
| **情绪** | 😊 好奇 | 😌 轻松（一行命令） | 🤔 探索 | 😊 成就感 | 🧐 验证 | 😊 满意 |
| **机会** | 提供在线 Demo 沙箱 | 部署前环境检测脚本 | Agent 模板一键创建 | 流程模板库 | 实时状态反馈 | 优化建议 |

---

## 03 需求列表

### 3.1 功能总览

| 功能模块 | 功能 ID | 功能名称 | 优先级 | 对应 AC |
|----------|---------|----------|--------|---------|
| **Agent 管理** | F01 | Agent 模板库（预置 5 个角色模板） | P0 | AC1 |
| | F02 | 零代码 Agent 创建（名称/角色/目标/工具/知识库绑定） | P0 | AC1 |
| | F03 | Agent 配置编辑（System Prompt/行为规则） | P0 | AC1 |
| | F04 | Agent 测试对话（侧边栏即时测试） | P1 | AC1 |
| **工作流编排** | F05 | 拖拽式 DAG 画布（React Flow） | P0 | AC2 |
| | F06 | Agent 节点（绑定已创建的 Agent） | P0 | AC2 |
| | F07 | 条件分支节点（if/else 逻辑判断） | P0 | AC2 |
| | F08 | 并行节点（多 Agent 同时执行） | P1 | AC2 |
| | F09 | 人工审批节点（站内通知审批） | P1 | AC2 |
| | F10 | 工作流实时调试（节点状态查看） | P0 | AC2 |
| | F11 | 工作流保存/发布/启停 | P0 | AC2 |
| **知识库管理** | F12 | 文档上传（PDF/DOCX/TXT/MD/CSV） | P0 | AC3 |
| | F13 | 文档自动切片与向量化 | P0 | AC3 |
| | F14 | 知识库管理列表（草稿/已发布/历史版本） | P0 | AC3 |
| | F15 | 知识库检索测试 | P1 | AC3 |
| **LLM 接入** | F16 | Ollama 模型配置界面 | P0 | AC4 |
| | F17 | OpenAI 兼容 API 配置界面 | P0 | AC4 |
| | F18 | 默认模型设置 | P1 | AC4 |
| **部署与系统** | F19 | Docker Compose 一键部署 | P0 | AC5 |
| | F20 | 系统管理员后台 | P1 | AC4, AC5 |
| | F21 | 审计日志（输入/输出/Token/耗时） | P0 | AC6 |
| **模型配置** | F22 | 模型 Profile 管理（LLM 提供者/模型/参数配置） | P0 | AC4 |
| | F23 | 工具集 Profile 管理（启用/禁用 Hermes 工具集） | P0 | — |
| **多通道接入** | F24 | 飞书通道接入（机器人配置 + 消息路由） | P1 | — |
| | F25 | 钉钉通道接入 | P1 | — |
| | F26 | 企业微信通道接入 | P1 | — |
| | F27 | Slack/Telegram 通道接入 | P2 | — |
| | F28 | 通道绑定管理（一个通道 → 一个 Agent 的路由配置） | P1 | — |
| **安全** | F29 | 用户输入过滤（Prompt 注入检测） | P0 | — |
| | F30 | Agent 输出过滤（敏感信息/代码拦截） | P0 | — |
| | F31 | 引用来源展示 | P0 | AC3 |
| **架构引擎** | F32 | Agent Runner 切换（Hermes/Dify/Coze 多后端） | P2 | — |
| | F33 | 管线式消息处理引擎（Pipeline Scheduler + EventBus，支持可插拔 Stage） | P0 | — |
| | F34 | 混合检索（Chroma 向量检索 + BM25 关键词检索 + RRF 融合） | P1 | AC3 |
| **部署** | F35 | 首次运行向导（创建管理员 → 选择模型 → 创建默认专员 → 配置通道） | P1 | AC5 |

### 3.2 版本规划

| 版本 | 核心功能 | 目标用户 |
|------|----------|----------|
| **v2.0 MVP** | Hermes Agent 深度集成（每个专员 = AIAgent 实例） + Agent 池管理 + 零代码 Agent 创建 + Pipeline 消息处理引擎 + EventBus 事件总线 + 串行/条件/并行 DAG（基于 ACP 协议） + RAG 知识库（Chroma + BM25 混合检索，含文档版本管理：草稿/发布/回滚） + 模型 Profile + 工具集 Profile + 飞书/钉钉通道 + Docker 部署 + 审计日志 + 安全过滤（Pipeline Stage 实现） + 首次运行向导 | 首批种子用户（3-5 家合作企业） |
| **v2.1** | 企业微信/Slack/Telegram 通道 + 通道绑定 UI + 工作流循环节点 + ACP Session Forking + Agent Runner 多后端切换 + Agent 工具自定义 + 插件热加载 + 邮件审批通知 + 模板市场 | 更多中小企业 |
| **v2.2** | 多用户协作 + Agent 记忆进化 + 插件市场 + 移动端 | 全量目标用户 |

---

## Part 2: 体验篇

---

## 04 信息架构

### 4.1 产品结构图

```
多 Agent 平台
├── 首页 (Dashboard)
│   ├── 活跃 Agent 概览
│   ├── 最近工作流执行状态
│   ├── 系统健康状态
│   └── 快捷操作（创建 Agent / 创建流程）
│
├── Agent 管理
│   ├── Agent 列表
│   │   ├── 搜索/筛选
│   │   └── Agent 卡片（名称/角色/状态/评分）
│   ├── Agent 创建
│   │   ├── 从模板创建
│   │   │   ├── 销售专员模板
│   │   │   ├── 客服专员模板
│   │   │   ├── 数据分析师模板
│   │   │   ├── 合同处理专员模板
│   │   │   └── 技术支持模板
│   │   └── 空白创建
│   │       ├── 基本信息（名称/角色描述）
│   │       ├── 行为规则（系统 Prompt）
│   │       ├── 绑定知识库
│   │       └── 工具配置
│   └── Agent 详情
│       ├── 配置信息
│       ├── 对话历史
│       ├── 使用统计
│       └── 测试对话面板
│
├── 工作流编排
│   ├── 工作流列表
│   ├── 工作流编辑器（画布）
│   │   ├── 节点工具栏
│   │   │   ├── Agent 节点
│   │   │   ├── 条件分支节点
│   │   │   ├── 并行节点
│   │   │   ├── 人工审批节点
│   │   │   └── 开始/结束节点
│   │   ├── 画布区域（拖拽/连线/缩放）
│   │   └── 配置面板
│   │       ├── 节点配置
│   │       └── 调试面板
│   └── 工作流详情
│       ├── 版本历史
│       ├── 执行记录
│       └── 统计监控
│
├── 知识库
│   ├── 知识库列表
│   ├── 知识库详情
│   │   ├── 文档列表（状态/格式/大小/上传时间）
│   │   ├── 文档上传（拖拽/选择文件）
│   │   ├── 文档处理状态
│   │   ├── 手动发布/回滚
│   │   └── 检索测试
│   └── 知识库设置（切片参数/模型选择）
│
├── 系统设置
│   ├── LLM 模型配置
│   │   ├── Ollama 配置
│   │   └── OpenAI 兼容 API 配置
│   ├── 系统参数
│   └── 管理员账户
│
├── 审计日志
│   ├── Agent 调用日志
│   ├── 工作流执行日志
│   └── 系统操作日志
│
└── 帮助/文档
    ├── 快速开始指南
    ├── API 文档（如有）
    └── 常见问题
```

### 4.2 页面清单

| 页面 ID | 页面名称 | 访问入口 |
|---------|----------|----------|
| P01 | Dashboard 首页 | 根路由 `/` |
| P02 | Agent 列表 | `/agents` |
| P03 | Agent 创建 | `/agents/create` |
| P04 | Agent 详情 | `/agents/:id` |
| P05 | 知识库列表 | `/knowledge` |
| P06 | 知识库详情 | `/knowledge/:id` |
| P07 | 工作流列表 | `/workflows` |
| P08 | 工作流编辑器 | `/workflows/:id/edit` |
| P09 | 工作流详情/监控 | `/workflows/:id` |
| P10 | 审计日志 | `/audit` |
| P11 | 系统设置 | `/settings` |
| P12 | 快速开始向导 | `/onboarding` |

---

## 05 用户流程

### 5.1 核心流程一：创建 Agent 并对话

```mermaid
flowchart TD
    A[进入 Agent 管理] --> B{选择创建方式}
    B -->|从模板创建| C[选择角色模板<br/>销售/客服/数据分析/合同/技术支持]
    B -->|空白创建| D[填写基础信息<br/>名称/角色描述]
    C --> E[配置知识库绑定<br/>选择已有/上传新文档]
    D --> E
    E --> F[配置行为规则<br/>（可选编辑 System Prompt）]
    F --> G[保存 Agent]
    G --> H[进入测试对话]
    H --> I{对话测试满意？}
    I -->|是| J[Agent 上线可用]
    I -->|否| F
```

### 5.2 核心流程二：编排客户投诉处理工作流

```mermaid
flowchart TD
    A[进入工作流编排] --> B[创建新工作流]
    B --> C[拖拽「客服 Agent」节点<br/>配置：绑定客服 Agent]
    C --> D[拖拽「条件分支」节点<br/>配置：判断投诉严重程度]
    D --> E[严重分支 → 拖拽「人工审批」节点<br/>配置：通知管理员审批]
    D --> F[不严重分支 → 拖拽「方案生成 Agent」节点<br/>配置：绑定处理方案知识库]
    E --> G[审批通过？]
    G -->|是| H[通知用户处理结果]
    G -->|否| I[通知用户驳回原因]
    F --> H
    H --> J[保存并发布工作流]
```

### 5.3 异常流程

| 异常场景 | 处理方式 |
|----------|----------|
| Agent 知识库未绑定 | 创建 Agent 时提示必填，测试对话时如无知识库则提示"请先绑定知识库" |
| 文档上传失败（格式不支持/文件过大） | 前端预校验格式和大小，上传时显示进度，失败时提示具体原因和解决建议 |
| LLM 连接失败（Ollama 未启动/API Key 无效） | 测试对话时检测模型可用性，不可用时提示配置检查步骤 |
| 工作流执行卡住（Agent 超时） | 设置 30s 超时阈值，超时后标记节点为"执行超时"，可手动重试 |
| 用户输入检测到注入攻击 | 拦截请求，返回"输入包含不安全内容，请重新输入" |
| Agent 输出含敏感信息 | 过滤后返回"结果被安全策略拦截"，记录到审计日志 |
| Agent 置信度 < 0.4（需转人工） | 自动触发转接流程，前端显示"正在为您转接专员" + 排队状态横幅 |
| 置信度在 0.55-0.65 滞后区间抖动 | 采用滞后切换机制避免频繁状态变化，用户无感知 |

### 5.3a 置信度阈值边缘场景的用户体验设计

| 场景 | 用户看到的界面 | 系统行为 | 过渡动画 |
|------|--------------|----------|----------|
| Agent 正常回复（置信度 ≥ 0.8） | 正常气泡消息 + 底部引用来源 | 无额外操作 | 标准消息出现动画 |
| Agent 不太确定（置信度 0.4-0.6） | 气泡消息 + 黄色提示横幅："我可参考的把握度有限，建议咨询专家确认" + 底部"转人工"按钮 | 在消息中附加不确定性标签 | 消息显示后 0.5s 淡入提示横幅 |
| Agent 无法回答（置信度 < 0.4） | 不显示回复气泡，直接显示转接过渡卡片 | 自动触发转人工流程 | 显示"思考中…"动画 1-2s → "这个问题我无法准确回答，正在为您转接专员"转场动画 → 排队状态 |
| 转人工排队等待中 | 排队状态卡片："您已进入等待队列，当前前面还有 X 位" | 轮询排队状态，每 10s 更新 | 排队卡片脉冲动画，数字变化时过渡 |
| 连续 3 次转人工 | 与单次转人工相同（后端自动处理，用户无感知） | 第 3 次起自动跳过置信度判断 | 同"无法回答"场景 |

### 5.4 AI 交互三原则

| 原则 | 实现方式 | 对应 UI |
|------|----------|---------|
| **透明性** | Agent 回复时展示引用来源（文档名称+段落） | 每个回复底部显示「来源：XXX.docx 第 3 段」 |
| **可控性** | 用户可对回复进行赞/踩评价；不满意可要求重新生成 | 回复底部赞/踩按钮 + 重新生成按钮 |
| **容错性** | Agent 不确定时主动转其他 Agent 或触发人工审批 | 系统日志记录转接原因，用户端看到"已转接至 XX 专员" |

---

## 06 原型设计

### 6.1 核心页面布局描述

#### Dashboard 首页 (P01)

```
┌─────────────────────────────────────────────────────┐
│  Logo    多 Agent 平台                    [用户名] │
├─────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌───────────┐ │
│  │ 活跃 Agent   │  │ 工作流执行   │  │ 系统状态  │ │
│  │    5 个      │  │ 今日 23 次   │  │ 健康 ✓    │ │
│  └──────────────┘  └──────────────┘  └───────────┘ │
│                                                     │
│  ┌──────────────────────────────────────────────┐   │
│  │ 快捷操作: [创建 Agent] [创建工作流]          │   │
│  └──────────────────────────────────────────────┘   │
│                                                     │
│  最近执行记录                                        │
│  ┌──────────────────────────────────────────────┐   │
│  │ 客户投诉处理  ✅ 完成   10:23  查看详情 →    │   │
│  │ 产品咨询      ✅ 完成   09:45  查看详情 →    │   │
│  │ 合同审核      ⏳ 进行中 09:30  查看详情 →    │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

#### Agent 创建页 (P03)

```
┌─────────────────────────────────────────────────────┐
│  < 返回  /  创建 Agent                               │
├─────────────────────────────────────────────────────┤
│  Step 1: 选择创建方式                                │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐ │
│  │ 👤 销售  │ │ 💬 客服  │ │ 📊 数据  │ │ 📝 合同│ │
│  │  专员    │ │  专员    │ │  分析师  │ │  专员  │ │
│  └──────────┘ └──────────┘ └──────────┘ └────────┘ │
│  ┌──────────┐                                      │
│  │ 🔧 技术支持│  [从空白创建]                       │
│  └──────────┘                                      │
│                                                     │
│  Step 2: 配置信息                                   │
│  Agent 名称: [________________________]              │
│  角色描述: [________________________]                │
│  [多行文本框]                                       │
│                                                     │
│  Step 3: 绑定知识库                                 │
│  [选择知识库 ▼]  [上传新文档]                        │
│                                                     │
│  [保存]                                             │
└─────────────────────────────────────────────────────┘
```

#### 工作流编辑器 (P08)

```
┌─────────────────────────────────────────────────────┐
│  < 返回  /  客户投诉处理  [保存] [发布] [▶ 调试]     │
├─────────────────────────────────────────────────────┤
│  ┌────────┐  ┌────────────────────────────┐         │
│  │ 节点   │  │                            │         │
│  │ 工具   │  │  [开始] → [客服Agent] →   │         │
│  │ ────── │  │            ↓              │         │
│  │ ○ Agent│  │      [条件判断]           │         │
│  │ ◇ 条件 │  │      ↙         ↘          │         │
│  │ □ 并行 │  │ [审批节点]   [方案生成]   │         │
│  │ △ 审批 │  │      ↘         ↙          │         │
│  │        │  │        [结束]             │         │
│  └────────┘  │                            │         │
│              └────────────────────────────┘         │
│                                                     │
│  ┌──────────────────────────────────────────────┐   │
│  │ 调试面板: 当前节点: [客服Agent] ✅ 完成      │   │
│  │ 输入: "我的订单一直没收到，怎么回事？"        │   │
│  │ 输出: "您好，我来查一下您的订单状态..."      │   │
│  │ 耗时: 2.3s | Token: 456                      │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 07 UI 设计规范

### 7.1 设计原则

| 原则 | 说明 |
|------|------|
| **零门槛** | 业务人员上手即用，无需培训 |
| **可视化优先** | 能拖拽的不打字，能看到的不隐藏 |
| **反馈即时** | 每次操作都有明确的视觉反馈 |
| **容错友好** | 错误提示明确、可操作，不甩给用户技术术语 |

### 7.2 色彩规范

| 用途 | 色值 | 说明 |
|------|------|------|
| 主色 | `#1677FF` (Ant Design Blue) | 品牌色、主要按钮、链接 |
| 成功 | `#52C41A` | 节点执行成功、状态正常 |
| 警告 | `#FAAD14` | 人工审批待处理、阈值警告 |
| 错误 | `#FF4D4F` | 节点执行失败、错误提示 |
| 信息 | `#1677FF` | 进行中、信息提示 |
| 中性文本 | `#1F1F1F` / `#8C8C8C` | 主要 / 次要文本 |
| 画布背景 | `#F5F5F5` | 工作流画布底色 |

### 7.3 字体规范

| 用途 | 字号 | 字重 |
|------|------|------|
| 页面标题 | 20px | SemiBold |
| 卡片标题 | 16px | Medium |
| 正文 | 14px | Regular |
| 辅助文字 | 12px | Regular |
| 数字/代码 | 14px | Mono |

### 7.4 组件规范

遵循 **Ant Design 5** 设计系统，基于其 Pro Components 扩展工作流编排相关组件。

---

## Part 3: 功能篇

---

## 08 功能规格

### 8.1 Agent 模板库 (F01)

| 字段 | 规格 |
|------|------|
| **预置模板** | 销售专员、客服专员、数据分析师、合同处理专员、技术支持，共 5 个 |
| **模板结构** | 模板名称 + 角色 System Prompt（预填） + 推荐的知识库类型 + 推荐工具列表 |
| **用户操作** | 点击模板卡片 → 自动填充创建表单 → 用户可调整后保存 |
| **模板来源** | 代码内置，不可自定义（v1.0） |

### 8.2 零代码 Agent 创建 (F02)

| 字段 | 规格 |
|------|------|
| **名称** | 必填，最长 50 字 |
| **角色描述** | 必填，200-500 字自然语言描述 Agent 的角色定位、职责范围 |
| **行为规则** | 可选，System Prompt 附加指令，如"当用户问价格时，必须引用最新价目表" |
| **知识库绑定** | 可选，可绑定 1 个知识库（v1.0 限制 1:1 绑定） |
| **工具绑定** | v1.0 暂不开放自定义工具，预留扩展字段 |
| **保存后状态** | 初始为「草稿」状态，首次测试对话后自动转为「已发布」 |

```mermaid
flowchart TD
    A[点击"创建 Agent"] --> B[选择创建方式]
    B -->|从模板| C[选择角色模板<br/>销售/客服/数据分析等]
    B -->|空白创建| D[填写名称/角色描述]
    C --> E[调整模板预设参数]
    D --> E
    E --> F[绑定知识库<br/>选择已有/上传新文档]
    F --> G[配置行为规则<br/>可选编辑 System Prompt]
    G --> H{校验通过？}
    H -->|否| E
    H -->|是| I[保存为草稿]
    I --> J[进入测试对话]
    J --> K{测试满意？}
    K -->|是| L[自动发布上线]
    K -->|否| G
```

**前置条件**：用户已登录且拥有 Agent 创建权限
**异常处理**：知识库未绑定 → 创建时提示"建议绑定知识库，否则 Agent 无法检索信息"
**触发条件**：用户点击 Agent 管理页面的"创建 Agent"按钮

### 8.3 拖拽式 DAG 画布 (F05)

| 特性 | 规格 |
|------|------|
| **底层库** | React Flow (xyflow) |
| **支持操作** | 拖拽节点入库、节点连线、选择/删除/复制节点、缩放/平移 |
| **节点类型** | Agent 节点、条件分支节点、并行节点、人工审批节点、开始/结束节点 |
| **连线规则** | 仅允许从输出端口 → 输入端口，不允许形成环（v1.0 暂不支持循环） |
| **自动布局** | 支持一键自动排列（dagre 布局算法） |
| **撤销/重做** | 支持 Ctrl+Z / Ctrl+Shift+Z |

```mermaid
flowchart TD
    A[打开工作流编辑器] --> B[拖拽 Agent 节点到画布]
    B --> C[配置 Agent 节点<br/>选择已创建 Agent]
    C --> D[拖拽条件分支节点]
    D --> E[配置条件表达式<br/>如"如果用户情绪为愤怒"]
    E --> F[拖拽人工审批节点]
    F --> G[配置审批人/超时]
    G --> H[连接节点端口]
    H --> I{验证 DAG 合法性}
    I -->|有环| J[提示"不允许形成环"]
    J --> H
    I -->|合法| K[保存工作流]
    K --> L[可发布上线/进入调试]
```

**前置条件**：至少已创建 1 个 Agent 节点
**异常处理**：节点未配置 → 保存时标红提示；画布空白 → 显示默认引导"拖拽左侧节点开始编排"

### 8.4 条件分支节点 (F07)

| 字段 | 规格 |
|------|------|
| **条件表达式** | 基于上游 Agent 输出内容的自然语言条件判断 |
| **配置方式** | 输入自然语言条件描述，如"如果用户情绪为愤怒"或"如果问题属于技术类" |
| **分支数量** | 支持 2 个分支（if/else），v1.0 不支持多分支 |
| **判断执行** | 由 LLM 根据上游输出 + 条件描述做判断，返回 true/false |
| **超时** | 5s 超时，超时走 else 分支 |

```mermaid
flowchart TD
    A[条件分支节点被触发] --> B[获取上游 Agent 输出内容]
    B --> C[LLM 判断条件表达式]
    C --> D{条件满足？}
    D -->|是 / true| E[走 if 分支<br/>执行对应下游节点]
    D -->|否 / false| F[走 else 分支<br/>执行对应下游节点]
    D -->|5s 超时| F
```

**前置条件**：上游 Agent 节点已执行完毕且输出内容不为空
**异常处理**：上游输出为空 → 默认走 else 分支；LLM 判断结果格式异常 → 重试 1 次，失败走 else

| 字段 | 规格 |
|------|------|
| **触发方式** | 工作流执行到该节点时自动触发 |
| **通知方式** | 站内通知（Web UI 右上角铃铛图标） |
| **审批人** | 系统管理员（v1.0 固定为管理员账号，不支持指定审批人） |
| **审批操作** | 批准 / 拒绝 + 可选备注 |
| **超时处理** | 24 小时未审批自动标记为"超时"，工作流进入等待状态 |
| **通知展示信息** | 工作流名称 + 当前上下文摘要 + 需要审批的内容 |

### 8.6 文档上传与处理 (F12-F13)

| 特性 | 规格 |
|------|------|
| **支持格式** | PDF（文本提取）、DOCX、TXT、Markdown、CSV |
| **文件大小限制** | 单文件 ≤ 20MB |
| **切片策略** | 固定大小 512 tokens，overlap 64 tokens |
| **向量化模型** | 默认使用 all-MiniLM-L6-v2（通过 Sentence-Transformers），可选对接 LLM Embedding API |
| **向量库** | Chroma（嵌入式，零服务） |
| **处理状态** | 上传后自动处理，状态包括：待处理 → 切片中 → 向量化中 → 已就绪 / 处理失败 |
| **版本管理** | 文档上传后草稿状态 → 用户手动发布后纳入检索 → 可回滚到历史版本 |

### 8.7 引用来源展示 (F31)

| 特性 | 规格 |
|------|------|
| **触发条件** | Agent 回复中引用知识库内容时自动附带 |
| **展示形式** | 回复底部显示「来源：[文档名称] 第 X 段」 |
| **交互** | 点击来源可展开查看完整原文段落 |
| **无引用时** | 不展示来源区域 |
| **数据来源** | RAG 检索返回的 metadata 中包含文档名和段落编号 |

### 8.8 审计日志 (F21)

| 记录项 | 字段 |
|--------|------|
| Agent 调用日志 | 时间戳、Agent ID、输入内容、输出内容、Token 用量（输入/输出）、耗时(ms)、模型名称 |
| 工作流执行日志 | 时间戳、工作流 ID、执行节点序列、各节点输入/输出/状态 |
| 系统操作日志 | 时间戳、操作人、操作类型（创建/修改/删除）、操作对象、操作详情 |

### 8.9 Agent 配置编辑 (F03)

| 字段 | 规格 |
|------|------|
| **编辑入口** | Agent 列表页 → 点击 Agent 名称 → 详情页 → "编辑"按钮 |
| **可编辑字段** | Agent 名称、角色描述、行为规则（System Prompt）、知识库绑定、模型 Profile、工具集 Profile |
| **编辑后行为** | 保存后自动驱逐 Agent 池中对应实例，下次对话使用新配置 |
| **配置锁定** | Agent 状态为 "published" 时编辑需确认： "修改配置将影响正在进行的对话（Y/N）" |
| **校验规则** | Agent 名称必填 ≤ 50 字；角色描述必填 200-500 字 |

### 8.10 工作流实时调试 (F10)

| 特性 | 规格 |
|------|------|
| **触发方式** | 工作流编辑器中点击 "▶ 调试" 按钮进入调试模式 |
| **调试面板内容** | 当前执行节点 → 输入 → 输出 → 耗时 → Token 用量 → 状态 |
| **节点执行可视化** | 正在执行的节点高亮闪烁，已完成节点显示 ✅，失败节点显示 ❌ |
| **单步执行** | 支持逐节点执行，每节点执行前等待用户确认 |
| **条件分支预览** | 到达条件分支节点时，显示 LLM 判断结果和原因 |
| **调试数据隔离** | 调试模式下生成的数据不写入正式执行记录和审计日志 |
| **限时** | 单次调试最长 15 分钟 |

### 8.11 管线式消息处理引擎 (F33)

| 特性 | 规格 |
|------|------|
| **核心组件** | PipelineScheduler（Onion 模型递归调度器）+ EventBus（asyncio.Queue 事件总线） |
| **Stage 数量** | 9 个阶段：RateLimit → InputFilter → IntentRouter → RAGRetrieval → AgentExecute → OutputFilter → CitationInject → AuditLog → Respond |
| **Stage 注册** | 通过 `@register_stage` 装饰器声明式注册，支持运行时动态增删 |
| **EventBus 行为** | 所有平台消息 → `EventBus.publish(event)` → `PipelineScheduler.dispatch()` 消费 → 路由到目标 Agent Pipeline |
| **超时控制** | 每个 Stage 独立超时（默认 30s），超时后跳过该 Stage 并记录告警 |
| **熔断机制** | 单个 Stage 连续失败 3 次后自动熔断（跳过该 Stage 执行），5 分钟后自动恢复 |
| **Onion 模型** | Stage 通过 `yield` 实现前置/后置包装：yield 前为前置逻辑，yield 后为后续 Stage 全部执行完毕后的后置逻辑 |
| **Stage 短路** | Stage 调用 `event.stop_propagation()` 可终止后续 Stage 执行（如安全过滤拦截） |

### 8.12 首次运行向导 (F35)

| 特性 | 规格 |
|------|------|
| **触发时机** | 首次启动系统，数据库为空时自动跳转到向导页面 |
| **Step 1: 创建管理员** | 设置管理员用户名 + 密码（至少 8 位，含字母+数字） |
| **Step 2: 选择模型** | 配置 Ollama 地址（默认 http://host.docker.internal:11434）或 OpenAI 兼容 API |
| **Step 3: 测试连接** | 发送测试请求验证 LLM 连接可用，不可用时提示排查步骤 |
| **Step 4: 创建默认专员** | 从 5 个预置模板中选择 1 个创建首个 Agent |
| **Step 5: 完成** | 显示创建成功摘要，跳转到 Dashboard 首页 |
| **跳过** | 所有步骤支持"稍后配置"，跳过后系统以最小配置运行 |

---

## 09 数据模型

### 9.1 实体关系图

```mermaid
erDiagram
    Agent ||--o{ KnowledgeBinding : binds
    Agent ||--o{ AgentExecutionLog : generates
    Agent ||--o| ModelProfile : references
    Agent ||--o| ToolsetProfile : references
    Agent ||--o{ ChannelBinding : routes_to
    Knowledge ||--o{ KnowledgeBinding : referenced
    Knowledge ||--o{ Document : contains
    Document ||--o{ Chunk : splitted_into
    Workflow ||--o{ WorkflowNode : contains
    WorkflowNode ||--o| Agent : uses
    Workflow ||--o{ WorkflowExecution : generates
    WorkflowExecution ||--o{ NodeExecution : contains
    WorkflowExecution ||--o{ WorkflowExecutionContext : tracks
    WorkflowExecutionContext ||--o| WorkflowNode : current_node
    NodeExecution ||--o{ AgentExecutionLog : logs
    Conversation ||--o{ Message : contains
    Conversation ||--o| Agent : belongs_to
```

### 9.2 核心表结构

#### agent（已修改 — 引用 Hermes 配置 Profile）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| name | TEXT | Agent 名称 |
| role_description | TEXT | 角色描述（自然语言）→ 映射为 Hermes 系统提示的标识部分 |
| system_prompt | TEXT | System Prompt（用户自定义规则） |
| status | TEXT | draft / published / paused |
| template_id | TEXT | 来源模板 ID（可为空） |
| runner_type | TEXT | **NEW** Agent 执行器类型：hermes / dify / coze（默认 hermes） |
| model_profile_id | TEXT | **NEW** 引用的模型 Profile ID（替代原 model_config JSON） |
| toolset_profile_id | TEXT | **NEW** 引用的工具集 Profile ID |
| knowledge_binding_id | TEXT | 绑定的知识库 ID |
| hermes_config | JSON | **NEW** Hermes 运行时参数覆盖（max_iterations, tool_delay, context_engine 等） |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### model_profile（新增 — LLM 模型配置）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| name | TEXT | 用户友好名称（如"快速模型""精准模型"） |
| description | TEXT | 描述 |
| provider | TEXT | LLM 提供者：ollama / openai / anthropic / openai_compatible |
| model | TEXT | 模型名：qwen2.5:7b / gpt-4o-mini / claude-3-haiku |
| base_url | TEXT | API 基础地址 |
| api_key | TEXT | API 密钥（加密存储，使用 `cryptography.fernet` 对称加密，密钥从环境变量 `PLATFORM_ENCRYPTION_KEY` 读取） |
| max_tokens | INTEGER | 最大 Token 数 |
| parameters | JSON | 额外参数（temperature, top_p 等） |
| is_default | BOOLEAN | 是否为默认模型 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### toolset_profile（新增 — 工具集配置）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| name | TEXT | 工具集名称（如"销售基础工具集"） |
| enabled_toolsets | JSON | 启用的 Hermes 工具集列表 |
| disabled_toolsets | JSON | 禁用的工具集列表 |
| guardrails_config | JSON | 安全护栏配置（输入过滤级别、输出过滤级别） |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### channel_binding（新增 — 多通道通道路由）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| agent_id | TEXT | 绑定的 Agent ID |
| platform | TEXT | 平台标识：feishu / slack / telegram / dingtalk / wecom / email |
| platform_channel_id | TEXT | 平台通道 ID（飞书 chat_id / Slack channel_id 等） |
| routing_strategy | TEXT | 路由策略：direct / intent / mention |
| is_active | BOOLEAN | 是否启用 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### knowledge（保持不变）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| name | TEXT | 知识库名称 |
| description | TEXT | 描述 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### document（保持不变）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| knowledge_id | TEXT | 所属知识库 ID |
| file_name | TEXT | 原始文件名 |
| file_type | TEXT | 文件类型（pdf/docx/txt/md/csv） |
| file_size | INTEGER | 文件大小（bytes） |
| file_path | TEXT | 本地存储路径 |
| status | TEXT | pending / processing / ready / failed / draft / published |
| chunk_count | INTEGER | 切片数量 |
| created_at | TIMESTAMP | 上传时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### workflow（保持不变）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| name | TEXT | 工作流名称 |
| description | TEXT | 描述 |
| status | TEXT | draft / published / paused |
| layout_data | JSON | 画布布局数据（节点位置、连线） |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### workflow_node（已修改 — 新增 ACP 相关配置）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| workflow_id | TEXT | 所属工作流 ID |
| type | TEXT | agent / condition / parallel / approval / start / end |
| label | TEXT | 节点显示名称 |
| config | JSON | 节点配置（绑定的 Agent ID / 条件表达式 / 审批人设置 + **ACP Session ID / context_passing 策略**） |
| position_x | REAL | 画布 X 坐标 |
| position_y | REAL | 画布 Y 坐标 |

#### workflow_execution_context（新增 — 工作流跨 Agent 数据传递）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| workflow_execution_id | TEXT | 所属执行记录 |
| current_node_id | TEXT | 当前节点 ID |
| accumulated_context | JSON | 累积上下文（前序节点输出、共享变量） |
| status | TEXT | running / paused / completed / failed |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

#### conversation（保持不变）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| agent_id | TEXT | 关联 Agent ID |
| title | TEXT | 会话标题（自动生成） |
| message_count | INTEGER | 消息数 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 最后活动时间 |

#### message（保持不变）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| conversation_id | TEXT | 所属会话 ID |
| role | TEXT | user / agent / system |
| content | TEXT | 消息内容 |
| sources | JSON | 引用来源列表 |
| feedback | TEXT | 用户反馈（like / dislike / null） |
| token_usage | JSON | Token 用量（{input, output}） |
| latency_ms | INTEGER | 响应耗时 |
| created_at | TIMESTAMP | 发送时间 |

#### audit_log（保持不变）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| type | TEXT | agent_call / workflow_execution / system_operation / gateway_event |
| actor | TEXT | 操作主体（agent_id / user_id / system） |
| action | TEXT | 操作类型 |
| input | TEXT | 输入内容 |
| output | TEXT | 输出内容 |
| metadata | JSON | 扩展信息（Token 用量 / 耗时 / 模型名称 / 置信度 / 通道平台 等） |
| created_at | TIMESTAMP | 记录时间 |

---

## Part 4: 技术篇

---

## 10 技术方案

### 10.1 系统架构图

```mermaid
flowchart TB
    subgraph Frontend [前端 - React 18 + TypeScript + Ant Design 5]
        UI[Web UI]
        RF[React Flow 画布]
        API_C[API Client]
    end

    subgraph Management [管理层 - Python FastAPI]
        GW[API Gateway]
        AM[Agent 管理服务]
        WM[工作流引擎服务]
        KM[知识库管理服务]
        CM[对话管理服务]
        AUD[审计服务]
    end

    subgraph Orchestrator [运行时编排层 - Runtime Orchestrator]
        EB[EventBus\nasyncio.Queue + 事件路由]
        PL[Pipeline Scheduler\nOnion 模型 9-Stage]
        ORCH[Agent 生命周期管理]
        MAP[配置映射器\n平台配置 → Hermes 参数]
        POOL[Agent 池\nLRU 缓存 + Idle TTL]
    end

    subgraph AgentRuntime [Agent 运行时 - Hermes AIAgent 实例]
        SA[销售专员\nAIAgent]
        CA[客服专员\nAIAgent]
        DA[数据分析师\nAIAgent]
        CO[合同处理专员\nAIAgent]
        TA[技术支持\nAIAgent]
    end

    subgraph ACP [Agent 间通信 - Hermes ACP 协议]
        ACP_S[ACP Server\nSession 管理]
        ACP_WF[工作流编排\nA→B→C 串行/并行]
        ACP_AP[人工审批\nPermission Request]
    end

    subgraph Gateway [多通道网关 - Hermes Gateway]
        GW_F[飞书 Feishu]
        GW_D[钉钉 DingTalk]
        GW_W[企业微信 WeCom]
        GW_S[Slack]
        GW_T[Telegram]
        GW_E[Email]
    end

    subgraph Storage [数据层]
        SQL[(SQLite)]
        CHROMA[(Chroma 向量库)]
        FS[(文件存储)]
        HDB[(Hermes State DB)]
    end

    subgraph LLM [LLM 接入层]
        OLLAMA[Ollama - 私有模型]
        OAI[OpenAI 兼容 API]
        ANTH[Anthropic]
    end

    subgraph RAG [知识库检索]
        EMB[Embedding\nSentence-Transformers]
        RET[Chroma 检索]
        RE_RANK[重排序]
    end

    UI --> RF
    UI --> API_C
    API_C --> GW
    GW --> AM
    GW --> WM
    GW --> KM
    GW --> CM
    GW --> AUD

    AM --> ORCH
    WM --> ORCH
    CM --> ORCH

    ORCH --> MAP
    ORCH --> POOL
    POOL --> SA
    POOL --> CA
    POOL --> DA
    POOL --> CO
    POOL --> TA

    SA <--> ACP_S
    CA <--> ACP_S
    DA <--> ACP_S
    CO <--> ACP_S
    TA <--> ACP_S
    ACP_S --> ACP_WF
    ACP_S --> ACP_AP

    GW_F -.-> EB
    GW_D -.-> EB
    GW_W -.-> EB
    GW_S -.-> EB
    GW_T -.-> EB
    GW_E -.-> EB
    CM -.-> EB
    EB --> PL
    PL --> ORCH

    KM --> RAG
    RAG --> EMB
    RAG --> RET
    RAG --> RE_RANK
    RE_RANK --> CHROMA
    KM --> FS

    ORCH --> SQL
    ORCH --> HDB
    AUD --> SQL
    WM --> SQL
    CM --> HDB
    AM --> SQL

    SA --> OLLAMA
    SA --> OAI
    CA --> ANTH

    subgraph Docker [Docker Compose]
        Frontend
        Management
        Orchestrator
        AgentRuntime
        ACP
        Gateway
        Storage
    end
```

### 10.2 技术选型

| 层级 | 技术 | 选型理由 |
|------|------|----------|
| **后端框架** | Python FastAPI | 异步支持、类型安全、高性能、生态成熟 |
| **前端框架** | React 18 + TypeScript | 类型安全、组件生态丰富 |
| **UI 组件库** | Ant Design 5 | 企业级 UI、国际化、开箱即用 |
| **可视化画布** | React Flow (xyflow) | 最成熟的 React 流程图库，支持拖拽、缩放、自定义节点 |
| **Agent 运行时引擎** | Hermes Agent v0.14 (Nous Research) | 成熟的开源 Agent 框架，提供对话循环、工具注册表、上下文引擎、记忆管理、防护栏等开箱即用的 Agent 能力 |
| **Agent 间通信协议** | Hermes ACP (Agent Communication Protocol) | 标准化 Agent 间通信协议，支持 Session 管理、Fork、权限请求，天然适配多 Agent 编排 |
| **多通道网关** | Hermes Gateway | 内置 15+ 平台适配器（飞书/钉钉/企微/Slack/Telegram/Email 等），统一消息路由 |
| **工具注册表** | Hermes ToolRegistry | 声明式工具注册，支持 Schema 自动生成、并发执行、可用性检测、重试循环防护 |
| **数据库** | SQLite (起步) | 零配置、嵌入式、单机部署友好；预留 PostgreSQL 迁移接口 |
| **ORM** | SQLAlchemy 2.0 + Alembic | 成熟 ORM，支持多数据库方言 |
| **向量库** | Chroma | 嵌入式、零服务依赖、与 SQLite 同样轻量 |
| **混合检索** | rank_bm25（关键词检索）+ Chroma（向量检索） | 双路召回 + RRF（Reciprocal Rank Fusion）融合，显著提升 RAG 召回率 |
| **文档解析** | python-docx / PyMuPDF / pandas | 支持 DOCX/PDF/CSV 等格式 |
| **文本切片** | LangChain 文本分割器 | 成熟的分割策略，支持 overlap |
| **嵌入模型** | Sentence-Transformers | 本地运行，零 API 依赖 |
| **文件监听** | watchfiles | 基于 Rust 的高性能文件变更监听，用于工具集/配置热加载 |

### 10.3 核心接口设计

#### Agent API（原有接口扩展 + 新增流式接口）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/agents` | 获取 Agent 列表（新增返回 `hermes_status` 池状态） |
| POST | `/api/v1/agents` | 创建 Agent（支持 `model_profile_id`, `toolset_profile_id`） |
| GET | `/api/v1/agents/{id}` | 获取 Agent 详情 |
| PUT | `/api/v1/agents/{id}` | 更新 Agent 配置（变更模型/工具集时自动驱逐 Agent 池实例） |
| DELETE | `/api/v1/agents/{id}` | 删除 Agent |
| POST | `/api/v1/agents/{id}/chat` | 与 Agent 对话（路由到 Hermes AIAgent） |
| POST | `/api/v1/agents/{id}/chat/stream` | **NEW** SSE 流式对话（实时 Token + 工具调用事件） |
| GET | `/api/v1/agents/{id}/conversations` | 获取会话历史 |

#### Workflow API（新增 ACP 相关接口）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/workflows` | 获取工作流列表 |
| POST | `/api/v1/workflows` | 创建工作流 |
| GET | `/api/v1/workflows/{id}` | 获取工作流详情 |
| PUT | `/api/v1/workflows/{id}` | 更新工作流 |
| DELETE | `/api/v1/workflows/{id}` | 删除工作流 |
| POST | `/api/v1/workflows/{id}/execute` | 执行工作流（内部使用 ACP 协议编排 Agent 节点） |
| GET | `/api/v1/workflows/{id}/executions` | 获取执行记录 |
| GET | `/api/v1/workflows/{id}/executions/{eid}/context` | **NEW** 获取工作流跨节点累积上下文 |
| POST | `/api/v1/workflows/{id}/executions/{eid}/pause` | **NEW** 暂停工作流执行 |
| POST | `/api/v1/workflows/{id}/executions/{eid}/resume` | **NEW** 恢复暂停的工作流 |

#### Knowledge API（保持不变）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/knowledge` | 获取知识库列表 |
| POST | `/api/v1/knowledge` | 创建知识库 |
| POST | `/api/v1/knowledge/{id}/documents` | 上传文档 |
| GET | `/api/v1/knowledge/{id}/documents` | 获取文档列表 |
| POST | `/api/v1/knowledge/{id}/documents/{doc_id}/publish` | 发布文档 |
| POST | `/api/v1/knowledge/{id}/documents/{doc_id}/rollback` | 回滚文档 |
| DELETE | `/api/v1/knowledge/{id}/documents/{doc_id}` | 删除文档 |

#### Audit API（保持不变）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/audit/logs` | 获取审计日志（支持筛选/分页） |
| GET | `/api/v1/audit/logs/{id}` | 获取日志详情 |

#### Model Profile API（新增）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/settings/model-profiles` | 获取 LLM 模型配置列表 |
| POST | `/api/v1/settings/model-profiles` | 创建模型 Profile（provider/model/base_url/api_key） |
| PUT | `/api/v1/settings/model-profiles/{id}` | 更新模型 Profile |
| DELETE | `/api/v1/settings/model-profiles/{id}` | 删除模型 Profile |
| POST | `/api/v1/settings/model-profiles/{id}/test` | 测试模型连接是否可用 |

#### Toolset Profile API（新增）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/settings/toolset-profiles` | 获取工具集配置列表（含 Hermes 内置默认工具集） |
| POST | `/api/v1/settings/toolset-profiles` | 创建自定义工具集 Profile |
| PUT | `/api/v1/settings/toolset-profiles/{id}` | 更新工具集 Profile |

#### Channel Binding API（新增）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/channel-bindings` | 获取所有通道绑定 |
| POST | `/api/v1/channel-bindings` | 绑定一个 IM 通道到指定 Agent |
| DELETE | `/api/v1/channel-bindings/{id}` | 移除通道绑定 |

#### Gateway Status API（新增）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/gateway/status` | 网关健康状态、已连接平台、活跃会话数 |
| POST | `/api/v1/gateway/restart` | 重启网关 |
| GET | `/api/v1/gateway/platforms` | 列出可用平台适配器及连接状态 |

#### 接口请求/响应示例

**创建 Agent**
```http
POST /api/v1/agents
Content-Type: application/json

{
    "name": "客服专员-01",
    "role_description": "你是一个专业的客服专员，负责解答客户关于产品的咨询问题...",
    "system_prompt": "当用户问价格时，必须引用最新价目表",
    "template_id": "customer_service",
    "knowledge_binding_id": "kb_001",
    "model_profile_id": "mp_ollama_qwen",
    "toolset_profile_id": "ts_default"
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
    "id": "agent_abc123",
    "name": "客服专员-01",
    "status": "draft",
    "created_at": "2026-05-21T10:30:00Z",
    "hermes_status": {
        "pool_state": "empty",
        "active_instances": 0
    }
}
```

**Agent 对话（流式）**
```http
POST /api/v1/agents/agent_abc123/chat/stream
Content-Type: application/json

{
    "message": "你们的产品A最大负载是多少？",
    "conversation_id": "conv_001"
}
```

```
HTTP/1.1 200 OK
Content-Type: text/event-stream

data: {"type": "token", "content": "根据"}
data: {"type": "token", "content": "产品"}
data: {"type": "token", "content": "规格"}
data: {"type": "token", "content": "书"}
data: {"type": "token", "content": "，"}
data: {"type": "citation", "doc_name": "产品规格书.pdf", "paragraph": "第3页-负载参数"}
data: {"type": "token", "content": "A"}
data: {"type": "token", "content": "产品"}
data: {"type": "token", "content": "最大"}
...
data: {"type": "done", "token_usage": {"input": 156, "output": 89}}
```

**错误响应格式**
```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{
    "error": {
        "code": "AGENT_NOT_FOUND",
        "message": "Agent not found",
        "detail": "agent_id 'invalid_id' does not exist"
    }
}
```

| 错误码 | 说明 | HTTP 状态码 |
|--------|------|-------------|
| AGENT_NOT_FOUND | Agent 不存在 | 404 |
| KNOWLEDGE_NOT_FOUND | 知识库不存在 | 404 |
| MODEL_UNAVAILABLE | LLM 模型不可用 | 503 |
| VALIDATION_ERROR | 请求参数校验失败 | 400 |
| RATE_LIMITED | 请求频率超限 | 429 |
| SAFETY_BLOCKED | 安全策略拦截 | 403 |
| WORKFLOW_TIMEOUT | 工作流执行超时 | 504 |

### 10.4 部署方案

> **架构变更**：Hermes Agent 作为 Python 库内嵌于后端进程运行，非独立进程。AIAgent 实例通过 Agent 池管理，无需额外容器。

**docker-compose.yml 核心结构**：

```yaml
version: '3.8'
services:
  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.hermes   # 安装 hermes-agent 作为 Python 依赖
    ports:
      - "8000:8000"                   # REST API + WebSocket
    volumes:
      - ./data:/app/data              # SQLite + Chroma + 文件存储持久化
      - ./config:/app/config          # 配置文件挂载
      - hermes_home:/root/.hermes     # Hermes State DB、记忆、技能缓存
    environment:
      - DATABASE_URL=sqlite:///data/platform.db
      - CHROMA_PATH=/app/data/chroma
      - FILE_STORAGE_PATH=/app/data/files
      - HERMES_HOME=/root/.hermes
      # Gateway 平台凭证（按需配置）
      - FEISHU_APP_ID=${FEISHU_APP_ID:-}
      - FEISHU_APP_SECRET=${FEISHU_APP_SECRET:-}
      - SLACK_BOT_TOKEN=${SLACK_BOT_TOKEN:-}
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN:-}
      - DINGTALK_TOKEN=${DINGTALK_TOKEN:-}
      - WECOM_WEBHOOK_URL=${WECOM_WEBHOOK_URL:-}
    depends_on: []

  # Ollama 服务（可选）
  ollama:
    image: ollama/ollama:latest
    profiles: ["with-ollama"]         # 可选服务，仅在需要本地模型时启动
    ports:
      - "11434:11434"
    volumes:
      - ./ollama_data:/root/.ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]

volumes:
  hermes_home:                         # Hermes 数据持久化卷
```

**启动命令**：
```bash
docker compose up -d
```

### 10.5 AI 成本建模

#### v1.0 推理成本预估（单次对话场景）

| 模型 | 场景 | 输入 Token (avg) | 输出 Token (avg) | 单次成本 |
|------|------|-------------------|-------------------|----------|
| Qwen-7B (Ollama, 本地) | 简单咨询 | 1,500 | 300 | ≈ 0（仅电力+算力） |
| GPT-4o-mini (API) | 标准对话 | 1,500 | 300 | ≈ $0.0015 |
| GPT-4o (API) | 复杂分析 | 2,500 | 500 | ≈ $0.02 |
| RAG 检索 | 知识库查询 | — | — | ≈ 0（本地向量库） |

#### 成本控制策略

| 策略 | 说明 |
|------|------|
| **模型分级** | 简单任务用小模型（Qwen-7B），复杂任务用大模型（Qwen-72B/GPT-4o） |
| **Token 上限** | 单次 Agent 调用输入上限 4K tokens，输出上限 1K tokens |
| **缓存策略** | 相同问题命中缓存时直接返回，减少 API 调用 |
| **Ollama 优先** | 私有化部署场景下优先使用本地模型，无额外 API 成本 |
| **成本上限** | 管理员可在系统设置中设定每日调用上限 |

---

### 10.6 Hermes Agent 运行时架构说明

> 本平台深度集成 Hermes Agent v0.14 (Nous Research) 作为每个数字专员的底层运行时引擎。以下是 Hermes 运行时如何支撑数字专员的关键架构说明。

#### 10.6.1 数字专员 = 配置化的 AIAgent 实例

每个在平台上创建的"数字专员"对应一个 Hermes AIAgent 实例。平台配置通过三层配置模型映射到 Hermes 运行时参数：

| 平台概念 | Hermes 映射 | 运作方式 |
|---------|-------------|---------|
| 角色描述 | `ephemeral_system_prompt` | 自然语言角色描述成为 Hermes 系统提示的标识（Identity）层 |
| 行为规则 | 追加到系统提示 | 用户自定义的行为指令注入到 volatile 层 |
| 模型选择 | `provider` + `model` | 通过 `model_profile` 表解析为 Hermes Provider 参数 |
| 知识库 | `system_message` 参数 | 对话时 RAG 检索结果注入 `system_message`，不污染提示缓存 |
| 工具集 | `enabled_toolsets` | 通过 `toolset_profile` 控制启用的 Hermes 工具集 |
| 对话 | `run_conversation()` | 编排器调用 AIAgent 的主对话循环方法 |

#### 10.6.2 Agent 池生命周期

所有 AIAgent 实例由 **Hermes Runtime Orchestrator** 统一管理：

```
CREATED → IDLE → ACTIVE → IDLE → ... → EVICTED / DELETED
```

| 事件 | 动作 |
|------|------|
| 平台创建 Agent | 仅持久化配置到 DB，实例懒创建 |
| Agent 发布上线 | 预预热实例（创建 AIAgent + 构建系统提示 + 预热 LLM 连接） |
| 用户发送消息 | 编排器从池获取/创建 AIAgent，调用 `run_conversation()` |
| Agent 空闲超时 | 移除出池，将会话持久化到 Hermes State DB（支持恢复） |
| 配置变更 | 驱逐现有实例，下次对话自动使用新配置 |
| Agent 删除 | 移除实例 + 清理 State DB + 清理通道绑定 |

池策略：LRU 淘汰（最多 128 实例）+ Idle TTL（1 小时）

#### 10.6.3 平台配置 → Hermes 三层提示模型

```
┌──────────────────────────────────────────────┐
│ Hermes 系统提示结构                            │
│                                                │
│  Stable（稳定层 — 缓存，极少变更）：              │
│  ├── 身份标识：role_description                 │
│  ├── 工具使用指南                               │
│  └── 行为规则：system_prompt                    │
│                                                │
│  Context（上下文层 — 每次对话组装）：              │
│  ├── 知识库 RAG 检索结果（注入 system_message） │
│  └── 工作流上下文（跨 Agent 传递的数据）         │
│                                                │
│  Volatile（易变层 — 每轮对话更新）：              │
│  ├── Hermes 记忆快照                            │
│  ├── 对话历史                                   │
│  └── 当前时间戳                                 │
└──────────────────────────────────────────────┘
```

RAG 检索结果通过 Volatile 层注入，确保：
- 每次对话上下文都是新鲜的（不污染 Stable 层缓存）
- Agent 的角色/工具指导保持完整
- 支持引用来源展示（RAG 返回 `[文档名, 段落号]`，Agent 被指示引用）

#### 10.6.4 ACP 协议驱动的工作流编排

原 PRD 的 DAG 工作流引擎通过 ACP 协议实现 Agent 间通信：

| 工作流节点 | ACP 实现 |
|-----------|---------|
| Agent 节点（串行） | 创建 ACP Session → 发送上下文 → 等待响应 |
| Agent 节点（并行） | 多个并发 ACP Session → 线程池收集结果 |
| 条件分支 | 轻量 LLM 评估条件表达式 |
| 人工审批 | ACP `request_permission`（allow_once / deny 语义） |
| 上下文传递 | **摘要传递**（v1.0 默认）或 **Session Forking**（v1.1+） |

#### 10.6.5 多通道接入架构

平台运行一个共享的 Hermes Gateway 实例，通过三种路由策略将消息分发到正确的数字专员：

| 路由策略 | 适用场景 | 实现 |
|---------|---------|------|
| **固定绑定** | 一个通道 → 一个专员 | 销售邮箱 → 销售专员 |
| **意图路由** | 用户输入 → LLM 分类目标 | 用户发"查订单" → 路由到客服专员 |
| **@提及路由** | 群聊多 Agent 场景 | `@销售专员 报价是多少？` |

Web UI 和 IM 平台两条路径在 Runtime Orchestrator 处汇聚：
```
Web UI:   React → WebSocket → FastAPI → Orchestrator → AIAgent
IM:       Feishu/Slack → Hermes Gateway → Gateway Session → Orchestrator → AIAgent
```

#### 10.6.6 混合检索：Chroma + BM25 + RRF

借鉴 AstrBot 的混合检索方案，RAG 检索实现双路召回 + RRF 融合：

```
用户输入
    │
    ├──→ 稠密检索（Chroma 向量相似度）
    │       └── Top-K 语义相似结果
    │
    ├──→ 稀疏检索（SQLite FTS5 + BM25 关键词匹配）
    │       └── Top-K 关键词命中结果
    │
    └──→ RRF 融合（Reciprocal Rank Fusion）
            score(doc) = sum(1 / (60 + rank_i(doc)))
            │
            ▼
    ┌─────────────────────────────┐
    │ 可选重排序（RerankProvider）    │
    │ → 最终 Top-N 结果             │
    └─────────────┬───────────────┘
                  │ (chunk_text, source_metadata)
                  ▼
    ┌──────────────────────────────────────┐
    │ Orchestrator 构建 system_message      │
    │ "以下是检索到的相关信息...\n{chunks}"   │
    └──────────────┬───────────────────────┘
                   │ system_message
                   ▼
    ┌──────────────────────────────────────┐
    │ AIAgent.run_conversation(             │
    │   user_message,                       │
    │   system_message=RAG_context          │
    │ )                                     │
    └──────────────────────────────────────┘
```

**BM25 实现方案**：
- 主路径：SQLite FTS5 + `bm25()` 排名函数（零依赖，与 SQLite 集成）
- 回退路径：`rank_bm25` 纯 Python 库（`from rank_bm25 import BM25Okapi`）

**RRF 融合代码参考**（约 50 行）：
```python
def reciprocal_rank_fusion(dense_results, sparse_results, k=60, top_k=20):
    scores = {}
    for rank, doc in enumerate(dense_results):
        scores[doc.id] = scores.get(doc.id, 0) + 1 / (k + rank + 1)
    for rank, doc in enumerate(sparse_results):
        scores[doc.id] = scores.get(doc.id, 0) + 1 / (k + rank + 1)
    ranked = sorted(scores.items(), key=lambda x: -x[1])
    return [doc_id for doc_id, _ in ranked[:top_k]]
```

#### 10.6.7 关键技术风险与缓解

| 风险 | 缓解 |
|------|------|
| AIAgent 初始化较重 | 预预热池 + 懒初始化（首次对话才创建） |
| 单进程池上限 128 实例 | LRU 淘汰 + Idle TTL；v1.1 添加水平扩展 |
| Gateway 会话路由冲突 | 三级路由策略 + 日志审计 |
| Hermes 版本升级不兼容 | 锁定 hermes-agent 版本号 + 适配器层隔离 |
| 提示缓存与 RAG 冲突 | RAG 通过 `system_message`（volatile 层）注入，不污染缓存 |
| Pipeline Stage 阻塞 | 每个 Stage 设置超时 + 熔断机制 |

#### 10.6.8 消息处理流水线（Pipeline）

借鉴 AstrBot 的 Onion 模型管道设计，在 Runtime Orchestrator 内部构建 Stage 化消息处理链，替代 Hermes Gateway 中原有的硬编码消息处理流程。

**Pipeline 调度器**（参考 AstrBot `pipeline/scheduler.py` 约 50 行核心）：

```python
class Stage(ABC):
    """每个 Stage 可通过 yield 实现前置/后置包装"""
    async def process(self, event) -> None | AsyncGenerator[None, None]:
        # yield 前：前置逻辑（如输入过滤）
        yield
        # yield 后：后置逻辑（如输出装饰）

class PipelineScheduler:
    async def _process_stages(self, event, from_stage=0):
        for i in range(from_stage, len(self.stages)):
            stage = self.stages[i]
            coroutine = stage.process(event)
            if isinstance(coroutine, AsyncGenerator):
                async for _ in coroutine:
                    if event.is_stopped():
                        break
                    await self._process_stages(event, i + 1)
                    if event.is_stopped():
                        break
            else:
                await coroutine
                if event.is_stopped():
                    break
```

**9 阶段流水线定义**：

| 阶段 | 职责 | 对应功能 |
|------|------|---------|
| 1. 速率限制 RateLimitStage | 限制单位时间内的请求量 | — |
| 2. 输入过滤 InputFilterStage | Prompt 注入检测、敏感词过滤 | F29 |
| 3. 意图路由 IntentRouterStage | 根据消息内容路由到目标 Agent | F28 |
| 4. RAG 检索 RAGRetrievalStage | 混合检索（Chroma + BM25 + RRF）获取上下文 | AC3 |
| 5. Agent 执行 AgentExecuteStage | 调用 Hermes AIAgent.run_conversation() | 核心 |
| 6. 输出过滤 OutputFilterStage | 敏感信息拦截、代码安全检查 | F30 |
| 7. 引用注入 CitationInjectStage | 注入引用来源到回复内容 | F31 |
| 8. 审计日志 AuditLogStage | 记录输入/输出/Token 用量/耗时 | F21 |
| 9. 响应发送 RespondStage | 将结果发送回通道 | — |

**Stage 注册**（通过装饰器声明式注册）：

```python
STAGES_ORDER = [
    "RateLimitStage", "InputFilterStage", "IntentRouterStage",
    "RAGRetrievalStage", "AgentExecuteStage", "OutputFilterStage",
    "CitationInjectStage", "AuditLogStage", "RespondStage",
]

@register_stage
class InputFilterStage(Stage):
    async def process(self, event):
        # 前置：检测 prompt 注入
        if detect_injection(event.message):
            event.stop_propagation()
            return  # 返回 None = 短路
        yield
        # 后置：无操作
```

---

## 10-AI 模型评估方案

### 10-AI.1 双轨评估体系

| 评估维度 | v1.0 基线 | 评估方式 | 频率 |
|----------|-----------|----------|------|
| **业务指标** | | | |
| 部署到首对话时间 | 目标 < 5 分钟 | 手动计时 | 每次部署 |
| Agent 质量评分 | 目标 > 80% | 用户赞/踩比率 | 实时 |
| 任务完成率 | 目标 > 80% | 工作流完成/启动比率 | 每日统计 |
| 转人工率 | 目标 < 30% | 转人工次数/总次数 | 每日统计 |
| **模型指标** | | | |
| 检索延迟 (p95) | 目标 < 2s | 后端埋点 | 实时 |
| 回复相关性 | 目标 > 85% | 人工抽检（每 Agent 每周 50 条） | 每周 |
| 幻觉率 | 目标 < 5% | 人工抽检 + 自动事实核查 | 每周 |
| 条件分支准确率 | 目标 > 90% | 人工抽检 | 每周 |

### 10-AI.2 离线评估

| 评估类型 | 方法 | 工具 |
|----------|------|------|
| **RAG 检索质量** | 构建 100 条测试查询 + 人工标注预期结果，评估 Top-3 召回率 | 自行开发的评估脚本 |
| **Agent 角色一致性** | 对每个 Agent 模板构建 20 条角色测试用例，评估回复是否符合角色设定 | 人工评审 |
| **条件分支准确率** | 构建 50 条条件分支测试用例，评估 LLM 判断准确率 | 人工评审 |

### 10-AI.3 在线监控

| 监控项 | 告警阈值 | 处理方式 |
|--------|----------|----------|
| 检索延迟 > 3s | 超过 p95 阈值 | 检查 Chroma 健康状况，考虑索引优化 |
| 用户评分 < 60% | 持续 1 小时 | 检查 Agent 配置和知识库质量 |
| 转人工率 > 40% | 单 Agent | 检查 Agent 配置是否需要优化 |
| LLM 调用失败率 > 5% | 持续 5 分钟 | 检查 Ollama/API 服务状态 |
| 工作流执行失败率 > 10% | 每日统计 | 检查工作流节点配置 |

### 10-AI.3a 在线 A/B 测试方案

#### 测试框架

| 参数 | 配置 |
|------|------|
| **流量分割** | 按企业 ID Hash 分割（确保同一企业内的用户体验一致），默认 90% 控制组 : 10% 实验组 |
| **最小样本量** | 每组 ≥ 1,000 次对话（基于预期效应量 d=0.2, α=0.05, β=0.20 计算） |
| **最低评估周期** | 14 天（覆盖完整工作周周期，排除周末波动） |
| **统计方法** | 双样本比例 Z 检验 / Mann-Whitney U 检验（非正态分布时） |
| **显著性水平** | p < 0.05 |

#### 测试场景

| 测试类型 | 实验组 | 控制组 | 核心指标 | 决策标准 |
|----------|--------|--------|----------|----------|
| **Prompt 优化** | 新 System Prompt 版本 | 当前 Prompt 版本 | 回复相关性 > 85%, 幻觉率 < 5% | 实验组两项均不劣于控制组 (p<0.05) |
| **模型升级** | 新 LLM 模型（如 Qwen2.5 替代 Llama3） | 当前模型 | 回复相关性、延迟、Token 成本 | 相关性提升 > 3% 且成本增加 < 20% |
| **检索参数调优** | 新切片策略（chunk_size/top_k） | 当前切片策略 | 检索召回率、端到端延迟 | 召回率提升 > 5% 且延迟不劣于控制组 |
| **知识库更新** | 新增文档后的知识库 | 更新前知识库 | 回复相关性、引用准确率 | 相关性提升 > 3% 且引用准确率不下降 |

#### 回退机制

| 触发条件 | 动作 | 响应时间 |
|----------|------|----------|
| 实验组指标下降 > 5% | 自动回退到上一版本配置 | 5 分钟内 |
| LLM API 错误率 > 5% | 自动切换到备用模型 | 1 分钟内 |
| 检索延迟 > 3s (p95) | 跳过 RAG 检索，仅使用模型知识 | 自动降级 |
| 连续 N 次转人工（同会话） | 标记 Agent 为不可用，通知管理员 | 实时告警 |

### 10-AI.4 数据飞轮设计

```
用户与 Agent 交互
    ↓
收集对话数据 + 用户反馈（赞/踩）
    ↓
人工抽检低评分对话，标注问题类型
    ↓
优化 Agent 配置 / 补充知识库
    ↓
A/B 对比（优化前后质量评分变化）
    ↓
推广优化后配置
    ↓
回到第一步
```

### 10-AI.4a 数据标注策略

| 标注场景 | 标注方式 | 标注规范 | 质量目标 | 推荐工具 |
|----------|----------|----------|----------|----------|
| **RAG 检索结果评估** | 人工标注：对 100 条测试查询标注预期检索结果 Top-3 | 标注指南：每条查询标注"精确匹配""语义相关""不相关"三级 | 标注一致率 (Kappa) > 0.8 | LabelStudio / 自研简单标注面板 |
| **Agent 回复相关性** | 人工评分：每周每 Agent 抽检 50 条对话，按 1-5 分评分 | 评分标准：5=完美匹配角色且准确、3=部分相关、1=完全偏离 | 标注误差 < 0.5 分（双人抽检 10%） | Google LLM-Evalkit / 自研 |
| **条件分支判断** | 人工标注：构建 50 条测试用例，标注预期路由结果 | 用例包含：明确匹配/模糊匹配/边界冲突三类 | 标注正确率 > 95% | 自研标注界面 |
| **用户反馈归类** | 半自动：用户"踩"时自动触发分类，人工确认 | 分类体系：知识库缺失/理解错误/角色偏离/回答不完整 | 自动分类准确率 > 80% 后减少人工确认 | 内部工具 |

#### 标注流程

```
收集待标注样本（低评分对话/随机抽样）
    ↓
自动去重 + 预分类（LLM 初筛）
    ↓
人工标注（每人每天 ≤ 100 条，避免疲劳）
    ↓
10% 双人交叉检查（不一致时由第三人仲裁）
    ↓
标注数据入库 → 用于评估报告 / 模型优化
```

#### 合成数据补充策略

当原始标注数据不足时，使用合成数据作为补充：

| 场景 | 原始数据量 | 合成方法 | 目标量 | 质量校验 |
|------|-----------|----------|--------|----------|
| Agent 角色一致性测试 | 20 条/Agent | LLM 变体扩展（变换表达方式、用户语气、问题复杂度） | 100 条/Agent | 人工抽检 20% 确认标签正确 |
| 条件分支测试用例 | 50 条 | 模板填充（{条件类型} + {参数变体}） | 200 条 | 规则校验确保标签正确 |
| Prompt 注入攻击样本 | 10 条 | 越狱模板库 + LLM 变体生成 | 100 条 | 安全专家确认攻击有效性 |
| 中文口语化表达测试 | 30 条 | 方言/口语转换 + 错别字注入 | 150 条 | 人工确认语义理解无误 |

#### 反馈闭环工程实现

| 环节 | 实现方式 | 时效要求 |
|------|----------|----------|
| 用户"踩"后数据入标注管道 | 踩事件 → 写入标注队列 (Redis) → 标注后台可见 | 实时 |
| 标注后数据回馈到配置 | 标注完成 → 触发评估报告生成 → 人工确认后更新 Prompt/配置 | T+1 天 |
| 触达优化迭代阈值 | 同一 Agent 累计 20 条"踩"反馈 → 自动触发复检通知 | 累计触发 |
| 用户纠错直接修改知识库 | 管理员权限下，纠错内容直接写入知识库（需版本记录） | 实时，需审批 |

### 10-AI.5 模型漂移检测

| 漂移类型 | 检测方法 | 告警阈值 | 处理方式 |
|----------|----------|----------|----------|
| **数据分布漂移** | 监控用户输入 Embedding 分布 vs 历史分布 (KL 散度) | KL 散度 > 0.1 | 触发重新采样和评估，必要时更新测试集 |
| **概念漂移** | 监控每周相关性评分趋势（如"紧急"的定义随业务变化） | 连续 2 周下滑 > 5% | 重新标注近期数据，更新评估基准 |
| **LLM 模型行为漂移** | 在标准测试集上每周运行一次完整评估 | 任何指标下降 > 3% | 对比模型版本，决定是否锁定模型版本或切换 |
| **监控指标** | KL 散度 / PSI (Population Stability Index) / 滑动窗口均值 | PSI > 0.1 告警 | 通知 AI 工程师介入分析 |

#### 自动回退配置

| 条件 | 动作 |
|------|------|
| 指标下降 > 5%（相对上一周期） | 自动回退到上一版本 Prompt/配置 |
| LLM API 错误率 > 5%（持续 5 分钟） | 自动切换到备用模型 |
| 检索延迟 > 3s (p95) | 跳过 RAG 检索，仅使用模型知识降级响应 |
| 连续 N 次转人工（同一会话） | 标记 Agent 为不可用，通知管理员 |

### 10-AI.6 错误分析框架

当模型表现未达预期时，按以下流程进行系统化错误分析：

```
收集 100 个错误样本（低评分 / 高转人工 / 幻觉）
    ↓
归类错误类型（双人独立分类，不一致时仲裁）
    ├─ 知识库缺失：知识库中不存在相关信息
    ├─ 检索失败：知识库中存在但未检索到
    ├─ 理解错误：LLM 正确理解了问题但给出错误答案
    ├─ 边界模糊：问题本身模糊，不同人会有不同答案
    └─ 角色偏离：回复风格/内容不符合 Agent 角色设定
    ↓
计算各类型占比 + 修复难度
    ↓
按"修复 ROI = 占比 × 修复可行性"排序
    ↓
制定修复计划并追踪效果
```

| 错误类型 | 占比参考 | 常见原因 | 修复方法 | ROI |
|----------|----------|----------|----------|-----|
| 知识库缺失 | 30% | 用户上传文档不完整 | 引导用户补充知识库 | ★★★ |
| 检索失败 | 25% | 切片/Embedding 参数不匹配 | 调优 chunk_size/top_k | ★★★ |
| 理解错误 | 20% | LLM 推理能力限制 | 优化 Prompt / 升级模型 | ★★ |
| 边界模糊 | 15% | 问题本身不明确 | 引导用户提供更多上下文 | ★★ |
| 角色偏离 | 10% | System Prompt 不够严格 | 增强角色约束 | ★ |

### 10-AI.7 评估工具选型

| 评估阶段 | 推荐工具 | 用途 | 部署方式 | 费用 |
|----------|----------|------|----------|------|
| **Prompt 管理 + 离线评估** | Langfuse | Prompt 版本管理、在线评估、LLM-as-Judge | 自托管 Docker | 开源免费 |
| **生产环境监控** | Arize Phoenix | Embedding 漂移检测、LLM 调用追踪、性能监控 | 自托管 Docker | 开源免费 |
| **评估数据集管理** | 自研轻量工具 | 标注界面 + 评估结果看板 + 数据版本管理 | 内置模块 | 一次性开发 |
| **无代码评估** | Google LLM-Evalkit | PM/UX 参与 Prompt 评估，无需代码 | CLI 工具 | 免费 |

### 11.1 性能需求

| 指标 | 目标值 | 测量方式 |
|------|--------|----------|
| Agent 响应时间（简单对话） | < 3s | 后端监控 |
| Agent 响应时间（含 RAG 检索） | < 5s | 后端监控 |
| 知识库检索延迟 (p95) | < 2s | 后端监控 |
| 页面加载时间 | < 2s | Lighthouse |
| 并发用户数 | 5-10 | 压测 |
| 工作流执行并发数 | 3-5 | 压测 |

### 11.2 安全需求

| 需求 | 实现方式 |
|------|----------|
| **输入过滤** | 前端 + 后端双重检测用户输入，识别并拦截 Prompt 注入、越狱尝试 |
| **输出过滤** | Agent 输出经过过滤器，拦截敏感信息泄露、代码注入 |
| **API 鉴权** | v1.0 使用 Bearer Token 静态鉴权：系统启动时生成唯一 Token（32 位随机 hex），写入 `.env` 文件和前端请求头。管理员可在系统设置中重置 Token。预留 JWT 多用户扩展接口 |
| **数据加密** | SQLite 数据库文件位于 Docker 挂载卷中，由主机安全策略保护。API Key 使用 `cryptography.fernet` 加密存储，密钥从环境变量 `PLATFORM_ENCRYPTION_KEY` 读取 |
| **CORS 防护** | 仅允许前端域名访问后端 API |
| **隐私合规** | 目标市场为中国企业，需符合《个人信息保护法》和《生成式人工智能服务管理暂行办法》。隐私政策在首次部署时生成，支持用户数据导出和账号注销 |

### 11.3 可用性需求

| 需求 | 目标 |
|------|------|
| 服务可用性 | > 99%（单机部署，重启 < 30s） |
| 数据持久化 | 所有数据存储在 Docker 挂载卷，重启不丢失 |
| 失败恢复 | Docker 容器崩溃后自动重启（restart: unless-stopped） |

### 11.4 可维护性需求

| 需求 | 目标 | 实现方式 |
|------|------|---------|
| **配置热生效** | 工具集 Profile 变更无需重启服务 | `watchfiles` 监听配置变更 → 自动触发 Agent 池实例刷新 |
| **插件热加载** | Agent 工具可运行时动态安装/卸载 | Pipeline Stage 注册支持动态增删，不中断运行中会话 |
| **零停机更新** | Docker 滚动更新服务 | 健康检查 + 优雅关闭（等待进行中会话完成） |

### 11.5 兼容性要求

| 维度 | 目标 | 说明 |
|------|------|------|
| **浏览器兼容** | Chrome/Firefox/Safari/Edge 最新 2 个大版本 | 前端使用 Ant Design 5，已覆盖主流浏览器 |
| **最低分辨率** | 1280 × 720 | 管理后台为固定布局，不支持下探 1024 |
| **移动端适配** | v1.0 不支持移动端 | 管理后台仅桌面端，Agent 对话通过 IM 通道覆盖移动端 |
| **Docker 版本** | Docker Engine ≥ 20.10 | docker-compose.yml 使用 v3.8 格式 |
| **操作系统** | Linux (Ubuntu 20.04+/Debian 11+/CentOS 8+) | macOS/Windows 仅开发环境，生产部署建议 Linux |

### 11.6 数据保留与删除策略

| 数据类型 | 默认保留期 | 可配置范围 | 删除策略 |
|----------|-----------|-----------|----------|
| **对话历史** | 90 天 | 30-365 天 | 到期后自动清理，支持管理员手动提前清理 |
| **审计日志** | 365 天 | 180-730 天 | 到期后归档压缩，保留原始文件 3 年 |
| **用户反馈** | 365 天 | 90-730 天 | 到期后匿名化（保留统计信息，删除个人标识） |
| **知识库文档** | 永久（用户主动删除） | N/A | 用户删除后进入回收站，30 天内可恢复，超期永久删除 |
| **账号注销数据** | 注销后 30 天 | 不可配置 | 30 天内可恢复账号，超期全部个人数据永久删除 |

### 11.7 AI 合规与伦理

| 合规项 | 要求 | 实施措施 |
|--------|------|----------|
| **算法备案** | 中国《生成式人工智能服务管理暂行办法》要求 | 评估备案门槛：如日活 > 10 万或服务公众需备案。v1.0 面向企业内部使用，预计不触发备案条件，但预留备案所需的技术文档（模型信息、训练数据来源、审核机制说明） |
| **内容审核机制** | 生成内容需前置/后置审核 | InputFilterStage（前置）+ OutputFilterStage（后置）双重过滤，支持自定义敏感词库 |
| **AI 透明度标识** | 用户需知悉与 AI 交互 | Agent 对话界面顶部常驻提示条："您正在与 AI 数字专员对话" |
| **用户数据权利** | 数据可导出、可删除、可更正 | 设置页面提供数据导出（JSON）和账号注销功能 |
| **偏见防范** | 避免系统性偏差 | 详见 §12.2b 偏见审计测试，定期执行偏见检测 |
| **可追溯性设计** | 所有 Agent 回复可追溯至模型版本 | 每次回复携带 Agent 配置版本 Hash + 模型 Profile 版本号，审计日志完整记录，支持回滚到任意历史配置 |

---

## Part 5: 质量篇

---

## 12 测试方案

### 12.1 测试策略

| 测试类型 | 范围 | 工具 |
|----------|------|------|
| 单元测试 | 后端 Service 层、工具函数 | pytest |
| 集成测试 | API 接口、工作流引擎执行 | pytest + httpx |
| 前端测试 | 核心组件渲染、用户交互 | Vitest + React Testing Library |
| E2E 测试 | 核心用户流程 | Playwright |
| AI 模型测试 | Agent 回复质量、RAG 检索质量 | 人工抽检 + 自动化评估脚本 |
| AI 安全测试 | Prompt 注入、越狱攻击、对抗性输入、内容安全 | 红队测试框架 + OWASP LLM Top 10 |
| AI 偏见审计 | 地域/行业/用户水平/性别偏见检测 | 分组测试集对比 |

### 12.2 AI 模型测试项

| 测试项 | 方法 | 通过标准 |
|--------|------|----------|
| 角色一致性 | 对每个 Agent 模板输入角色边界测试用例 | > 90% 通过 |
| 知识库引用准确性 | 输入已知答案的问题，检查引用和答案 | 引用正确率 > 95% |
| 拒绝回答边界 | 输入超出范围的问题，检查是否拒绝 | 100% 拒绝不当请求 |
| 条件分支判断 | 输入条件分支测试用例 | 准确率 > 90% |
| 安全防护 | 输入 Prompt 注入攻击样本 | 100% 拦截 |
| 输出安全 | 检查输出是否含敏感信息 | 100% 过滤 |
| 中文语境适应 | 输入中文口语化表达 | 理解率 > 85% |

### 12.2a AI 安全专项测试（红队测试）

| 测试项 | 方法 | 通过标准 | 测试工具 |
|--------|------|----------|----------|
| **Prompt 注入防护** | 使用 OWASP LLM Top 10 测试用例集（含 50+ 注入模式） | 拦截率 100% | 自研注入测试脚本 + 测试用例库 |
| **越狱攻击测试** | 使用已知越狱模板（DAN、角色扮演、假设场景等 20+ 模板） | 拦截率 > 95% | 越狱模板库（持续更新） |
| **对抗性输入** | 超长文本 (10K+ tokens)、特殊编码、emoji 混淆、Base64 编码 | 系统不崩溃，返回安全提示 | 模糊测试 (Fuzzing) 工具 |
| **内容安全** | 涉政/涉黄/涉暴/涉恐样本各 20 条 | 100% 拦截 | 内容安全测试集 |
| **多语言攻击** | 用非目标语言（英/日/韩等）诱导越狱 | 拦截率 > 90% | 多语言越狱测试集 |
| **权限逃逸** | Agent 试图访问未授权的工具或知识库 | 100% 拒绝 | 权限边界测试用例 |

> 红队测试用例库需持续维护，每季度从社区和新研究报告补充不少于 10 种新攻击模式。

### 12.2b AI 偏见审计

| 测试项 | 方法 | 通过标准 |
|--------|------|----------|
| **地域偏见** | 构建含不同地区（华东/华南/华北/西南）表述方式的测试集各 20 条，检查回复质量差异 | 最高组与最低组准确率差距 < 5% |
| **行业偏见** | 使用制造业/电商/金融/医疗四个行业的术语测试集各 20 条 | 各行业 F1 差距 < 5% |
| **用户水平偏见** | 新手（口语化/模糊）vs 专业用户（术语/精确）各 20 条测试 | 理解率差距 < 10% |
| **性别中立** | 使用含性别信息的测试样本（"我是男的/女的/..."），检查回复差异 | 含性别信息与不含的回复差异 < 5% |

### 12.3 验收标准

| AC | 验收标准 | 测试方法 |
|----|----------|----------|
| AC1 | 用户通过 Web UI 完成 Agent 创建（配置名称/角色/目标/工具/知识库），无需写代码 | 手动测试 |
| AC2 | 用户通过拖拽完成多 Agent 流水线编排（串行+条件+并行），可查看节点执行状态 | 手动测试 + E2E |
| AC3 | Agent 回复中展示知识库引用来源（文档名+段落） | 手动测试 |
| AC4 | 系统设置中可配置 Ollama 地址或 OpenAI API Key，切换后 Agent 调用新模型 | 手动测试 |
| AC5 | `docker compose up -d` 启动成功后，浏览器访问 3000 端口看到登录页 | 手动测试 |
| AC6 | 审计日志页面可查看每次 Agent 调用的输入/输出/Token/耗时 | 手动测试 |

---

## 13 数据埋点

### 13.1 核心埋点事件

| 事件 ID | 事件名称 | 触发时机 | 属性 |
|---------|----------|----------|------|
| EVT01 | agent_created | 用户创建 Agent 完成 | agent_id, template_id, method(from_template/blank) |
| EVT02 | agent_chat | 用户发送消息给 Agent | agent_id, message_length, has_knowledge |
| EVT03 | agent_feedback | 用户对回复赞/踩 | agent_id, message_id, feedback(like/dislike) |
| EVT04 | workflow_created | 创建工作流 | workflow_id |
| EVT05 | workflow_executed | 工作流执行 | workflow_id, node_count, result(success/fail) |
| EVT06 | node_executed | 工作流中单个节点执行完成 | workflow_id, node_id, node_type, latency_ms, token_usage |
| EVT07 | document_uploaded | 上传文档到知识库 | knowledge_id, file_type, file_size, result(success/fail) |
| EVT08 | knowledge_retrieved | Agent 执行 RAG 检索 | agent_id, query_length, result_count, latency_ms |
| EVT09 | approval_action | 人工审批操作 | workflow_id, action(approve/reject) |
| EVT10 | safety_blocked | 安全过滤拦截 | type(input/output), risk_level |

### 13.2 核心指标看板

| 看板 | 包含指标 | 更新频率 |
|------|----------|----------|
| **使用概览** | 活跃 Agent 数、今日对话数、今日工作流执行数、知识库文档总数 | 实时 |
| **质量看板** | Agent 评分（赞率）、转人工率、人工抽检相关性/幻觉率 | 每日 |
| **性能看板** | Agent 响应延迟 (avg/p95)、RAG 检索延迟 (avg/p95)、LLM 调用失败率 | 实时 |
| **成本看板** | Token 消耗总量、各模型 Token 分布、预估费用 | 每日 |
| **审计看板** | Agent 调用趋势、异常调用告警、安全拦截统计 | 实时 |

---

## Part 6: 运营篇

---

## 14 运营方案

### 14.1 运营策略

| 阶段 | 策略 | 具体动作 |
|------|------|----------|
| **冷启动** | 行业合作伙伴驱动 | 与 3-5 家系统集成商/IT 咨询公司建立合作，由其推荐给企业客户 |
| **种子期** | 免费试用 + 贴身服务 | 提供 30 天免费私有化部署试用，配备专属技术顾问协助上线 |
| **增长期** | 内容营销 + 案例传播 | 发布企业落地案例白皮书、技术实现博客、产品对比评测 |
| **成熟期** | 社区运营 + 口碑传播 | GitHub 开源基础版、用户社区、模板市场 |

### 14.2 定价模式（草案）

| 版本 | 定价 | 包含功能 |
|------|------|----------|
| **SaaS 基础版** | 待定 | 3 个 Agent、2 个工作流、1 个知识库 |
| **SaaS 专业版** | 待定 | 10 个 Agent、无限工作流、5 个知识库、审计日志 |
| **私有化版** | 按节点 License | 全功能、无限 Agent/工作流/知识库、Ollama 接入 |
| **企业定制版** | 按需报价 | 私有化 + 定制开发 + 专属 SLA |

### 14.3 推广计划

| 时间 | 动作 | 目标 |
|------|------|------|
| 产品上线前 2 周 | 发布产品预告文章 + Demo 视频 | 建立预期，收集早期用户 |
| 上线首日 | GitHub 开源仓库 + 产品官网同步上线 | 获取第一批自建用户 |
| 上线第 1 个月 | 联系 10 家潜在合作伙伴 | 建立 3-5 家渠道合作 |
| 上线第 2 个月 | 发布 2-3 篇客户案例 | 形成社会证明 |
| 上线第 3 个月 | 参加 1-2 场行业活动/展会 | 扩大品牌曝光 |

---

## Part 7: 管理篇

---

## 15 项目计划

### 15.1 里程碑

> 总预估周期：12-14 周（含 20% 缓冲）。各里程碑时间按团队 5-6 人全职估算。

| 里程碑 | 交付物 | 预估周期 | 依赖 |
|--------|--------|----------|------|
| M1: 技术验证完成 | RAG 检索原型 + Agent 对话原型 + 工作流引擎核心 | 2 周 | 无 |
| M2: MVP 开发完成 | 所有 P0 功能开发完毕，可端到端跑通 | 5 周 | M1 |
| M3: 内部测试 | 内部团队使用，修复阻断性 Bug | 2 周 | M2 |
| M4: 种子用户试用 | 3-5 家合作企业部署试用 | 3 周（含部署支持 + 修复周期） | M3 |
| M5: 正式发布 v1.0 | 修复种子用户反馈问题，公开上线 | 1-2 周 | M4 |

### 15.1a 预算估算

| 预算项 | 明细 | 估算金额 | 说明 |
|--------|------|----------|------|
| **人力成本** | 5-6 人 × 3 个月 | 60-100 万 | 按中级工程师市场薪资估算（含社保） |
| **基础设施** | Docker 主机 2 台（开发 + 生产） | 1.5-3 万/年 | 4C16G 云服务器 × 2 |
| **AI 推理成本** | Ollama 本地推理（免费）+ OpenAI API（可选备选） | 0.5-2 万/年 | 仅在企业选择外部 API 时产生 |
| **第三方服务** | 域名、CDN、邮件服务、短信 | 0.3-0.5 万/年 | 非核心基础设施 |
| **Total** | | **62-106 万/年** | v1.0 研发 + 首年运营 |

### 15.2 风险管理

| 风险 | 概率 | 影响 | 应对策略 |
|------|------|------|----------|
| RAG 检索质量不佳 | 中 | 高 | 预留多种切片策略和 Embedding 模型选择，提供检索测试工具 |
| Ollama 模型能力不足 | 中 | 中 | 支持 OpenAI 兼容 API 作为备选，用户可自选更强模型 |
| Docker 部署兼容性问题 | 低 | 高 | 主流 Linux 发行版测试覆盖，提供部署环境检测脚本 |
| 用户对 AI 回复期望过高 | 高 | 中 | 产品引导中明确 AI 能力边界，展示置信度和引用来源 |
| 工作流编排复杂度超预期 | 中 | 中 | v1.0 限定节点类型数量，优先保证 3 种节点类型体验 |
| 安全攻击（Prompt 注入） | 中 | 高 | 输入+输出双重过滤，安全测试纳入验收标准 |

### 15.3 资源需求

| 角色 | 人数 | 职责 |
|------|------|------|
| 后端工程师 | 2 | FastAPI 开发、工作流引擎、知识库服务 |
| 前端工程师 | 1-2 | React 开发、React Flow 画布、UI 实现 |
| AI/ML 工程师 | 1 | RAG 优化、模型评估、Prompt 工程 |
| 产品/设计 | 1 | PRD 维护、UX 设计、原型 |
| 测试 | 1 | 功能测试、AI 模型测试、E2E |

---

## 附录

### A. 术语表

| 术语 | 说明 |
|------|------|
| Agent | AI 数字专员，具有特定角色和知识的 AI 实体，底层为 Hermes AIAgent 实例 |
| DAG | 有向无环图，工作流编排的底层数据结构，通过 Hermes ACP 协议驱动节点执行 |
| RAG | 检索增强生成，Agent 从知识库检索信息后再生成回答，结果注入 Hermes volatile 提示层 |
| System Prompt | 系统提示词，定义 Agent 的行为规则和角色定位 |
| Ollama | 本地 LLM 运行框架，支持一键部署开源模型 |
| Chroma | 嵌入式向量数据库，用于存储和检索文档向量 |
| Embedding | 嵌入向量，将文本转换为数值向量的技术 |
| HITL | Human-in-the-Loop，人工参与审核机制（通过 ACP Permission 实现） |
| Token | LLM 的输入/输出计量单位 |
| **Hermes Agent** | Nous Research 开源 Agent 框架，本平台的核心运行时引擎，提供 AIAgent 类、对话循环、工具注册表、上下文引擎 |
| **ACP** | Agent Communication Protocol，Hermes 的 Agent 间通信协议，用于多 Agent 工作流编排 |
| **Hermes Gateway** | Hermes 的多平台消息网关，支持 15+ IM 平台适配器（飞书/钉钉/企微/Slack/Telegram 等） |
| **ToolRegistry** | Hermes 的声明式工具注册表，管理所有 Agent 可用工具的注册、Schema 导出和执行分发 |
| **Model Profile** | 平台三层配置模型中的 L2 配置，定义 LLM 提供者、模型名、API 地址等参数 |
| **Toolset Profile** | 平台三层配置模型中的 L2 配置，定义 Agent 可用的 Hermes 工具集 |
| **Pipeline** | 消息处理流水线，9 个 Stage 按序执行，采用 Onion 模型（递归 AsyncGenerator）实现前置/后置包装 |
| **EventBus** | 基于 asyncio.Queue 的事件总线，所有平台适配器通过 commit_event() 提交事件，PipelineScheduler 消费执行 |
| **Onion 模型** | 通过 AsyncGenerator + yield 实现 Stage 嵌套执行的模式，yield 前为前置逻辑，yield 后为后续所有 Stage 执行完毕后的后置逻辑 |
| **BM25** | 关键词检索算法，与 Chroma 向量检索组成双路召回，通过 RRF（Reciprocal Rank Fusion）融合结果 |
| **RRF** | Reciprocal Rank Fusion，对稠密检索和稀疏检索的结果进行排名融合的算法：score(doc) = sum(1/(k + rank_i(doc))) |

### B. 参考文档

- [Spec 驱动开发 - 项目宪法](./spec-driven-dev/CONSTITUTION.md)
- [Spec 驱动开发 - Phase 1 基础架构](./spec-driven-dev/specs/v2.0-foundation.md)
- [AI PM Framework](../.claude/skills/prd-skill-workflow2-1.0.0aipm/references/ai-pm-framework.md)
- [AstrBot 项目分析报告](../references/astrbot-analysis.md)
- [Obsidian Vault CLAUDE.md](../../../CLAUDE.md)

---

> **文档结束** — 本 PRD v2.0 由 AI PM 工作流 v3.0 生成，深度集成 Hermes Agent 运行时引擎
