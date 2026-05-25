# UI/UX 设计规范 v2.0 — 多 Agent 数字专员协作平台

> **版本**：v2.0 | **生成日期**：2026-05-21 | **设计引擎**：UI/UX Pro Max v2.5 (AI-Native UI + Real-Time Monitoring)
> **架构基线**：架构设计 v2.0 (3-Phase Pipeline + SSE v2 + AgentPool 并发隔离 + 背压机制)

---

## 目录

1. [设计原则](#1-设计原则)
2. [设计系统令牌](#2-设计系统令牌)
3. [Ant Design 5 主题配置](#3-ant-design-5-主题配置)
4. [页面级设计规范](#4-页面级设计规范)
5. [核心组件设计指南](#5-核心组件设计指南)
6. [UX 交互模式](#6-ux-交互模式)
7. [响应式与可访问性](#7-响应式与可访问性)
8. [实现检查清单](#8-实现检查清单)

---

## 1. 设计原则

### 1.1 核心定位

| 维度 | 定位 |
|------|------|
| 产品类型 | 企业级 B2B SaaS — AI Agent 管理协作平台 |
| 目标用户 | 开发者、运维人员、AI 应用管理者 |
| 设计语言 | **AI-Native UI** — 极简 Chrome + 流式交互 + 实时状态感知 |
| 风格基础 | Flat Design（零阴影、清洁线条）+ AI-Native（流式文本、打字指示器） |
| 辅助风格 | Real-Time Monitoring（Agent 状态脉冲、实时指标） |

### 1.2 六条设计原则

```
1. AI Native First —— 从 AI 交互的瞬时性、不确定性、流式输出出发设计 UI
   → 流式文本渲染、打字指示器、Thinking 状态可视化

2. 状态可见性 —— Agent 生命周期（创建→运行→错误→恢复）全程可视化
   → 实时状态脉冲指示器、Agent 健康度仪表盘、连接状态标识

3. 清晰优先 —— 复杂 Agent 编排可视化，拒绝认知过载
   → 分步向导、渐进式披露、信息层级分明

4. 数据驱动 —— Dashboard 优先展示关键指标，信息密度合理
   → 趋势箭头、KPI 卡片、Sparkline 微图表

5. 一致可靠 —— 全平台统一的设计语言，降低学习成本
   → Ant Design 5 Token 系统统一驱动

6. 反馈闭环 —— 所有 AI 响应支持用户反馈
   → 赞/踩、转人工、置信度提示条
```

### 1.3 情感基调

| 维度 | 取值 |
|------|------|
| 语调 | 专业（Professional）— 自信、精确、不花哨 |
| 色彩情绪 | 信任蓝 `#2563EB` + AI 紫 `#6366F1` + 橙色 CTA `#F97316` |
| 视觉密度 | 中等偏高（Data-Dense），适合专业用户 |
| 动效风格 | 克制有用 — 150-300ms，聚焦反馈而非装饰 |
| 特殊效果 | 流式文本动画、打字指示器 3-dot pulse、状态脉冲光晕 |

---

## 2. 设计系统令牌

### 2.1 配色方案

基于 **SaaS (General)** 色板的信任蓝主色 + **B2B Service** 专业中性色 + **AI-Native UI** AI 紫色标注：

#### 主色板

| Token | 色值 | 用途 | WCAG |
|-------|------|------|------|
| `--color-primary` | `#2563EB` | 主色调：按钮、链接、激活态 | AA 4.5:1 |
| `--color-primary-hover` | `#1D4ED8` | 主色 Hover | AA 4.5:1 |
| `--color-primary-active` | `#1E40AF` | 主色点击态 | AAA 7:1 |
| `--color-secondary` | `#3B82F6` | 辅助色：次要按钮、标签 | AA 4.5:1 |
| `--color-accent` | `#F97316` | 强调色：主要 CTA、重要操作 | AA 4.5:1 |
| `--color-accent-hover` | `#EA580C` | 强调色 Hover | AA 4.5:1 |
| `--color-ai-accent` | `#6366F1` | **AI 标识色**：AI 标签、Chat 标识、Thinking 状态 | AA 4.5:1 |
| `--color-ai-accent-hover` | `#4F46E5` | AI 标识色 Hover | AA 4.5:1 |

#### 中性色板

| Token | 色值 | 用途 |
|-------|------|------|
| `--color-bg` | `#F8FAFC` | 页面背景 |
| `--color-bg-elevated` | `#FFFFFF` | 卡片、弹窗、下拉菜单背景 |
| `--color-bg-hover` | `#F1F5F9` | 悬停行背景 |
| `--color-bg-muted` | `#E9EFF8` | 静默背景 |
| `--color-border` | `#E2E8F0` | 边框、分割线 |
| `--color-border-light` | `#F1F5F9` | 弱边框 |
| `--color-text` | `#1E293B` | 主文本 |
| `--color-text-secondary` | `#64748B` | 次要文本 |
| `--color-text-tertiary` | `#94A3B8` | 辅助文本 |
| `--color-text-disabled` | `#CBD5E1` | 禁用文本 |

#### 语义色板

| Token | 色值 | 用途 |
|-------|------|------|
| `--color-success` | `#10B981` | 成功：Agent 在线、操作成功 |
| `--color-warning` | `#F59E0B` | 警告：配置缺失、低配额 |
| `--color-error` | `#DC2626` | 错误：Agent 离线、操作失败 |
| `--color-info` | `#3B82F6` | 信息：提示、通知 |

#### Agent 状态色板

| Token | 色值 | 状态 | 脉冲动画 |
|-------|------|------|---------|
| `--status-online` | `#10B981` | 在线 | 绿色呼吸脉冲 |
| `--status-offline` | `#94A3B8` | 离线 | 静态灰色 |
| `--status-error` | `#DC2626` | 错误 | 红色闪烁脉冲 |
| `--status-paused` | `#F59E0B` | 暂停 | 静态橙色 |
| `--status-thinking` | `#6366F1` | Thinking | 紫色渐变脉冲 |

#### 数据可视化色板

```typescript
const chartColors = [
  '#2563EB', // 蓝 — 主色
  '#10B981', // 绿 — 成功指标
  '#F59E0B', // 金 — 警告指标
  '#EF4444', // 红 — 错误指标
  '#6366F1', // 紫 — AI 相关指标
  '#EC4899', // 粉 — 辅助指标
  '#06B6D4', // 青 — 连接/网络指标
  '#F97316', // 橙 — CTA 指标
];
```

### 2.2 字体方案

**主方案：Plus Jakarta Sans（单族系）**

单字重家族在 Ant Design 生态中最简洁，适用于通用 UI。

| 层级 | 字重 | 字号 | 行高 | 场景 |
|------|------|------|------|------|
| H1 | ExtraBold 800 | 28px | 1.2 | 页面标题 |
| H2 | Bold 700 | 22px | 1.3 | 区块标题 |
| H3 | SemiBold 600 | 18px | 1.4 | 卡片标题 |
| H4 | SemiBold 600 | 16px | 1.4 | 分组标题 |
| Body | Regular 400 | 14px | 1.5 | 正文 |
| Body Small | Regular 400 | 12px | 1.5 | 辅助文字、表格内容 |
| Label | Medium 500 | 12px | 1.5 | 标签、元信息 |

**代码字体：JetBrains Mono**

用于代码块、标识符、技术数据展示。

| 层级 | 字重 | 字号 | 场景 |
|------|------|------|------|
| Code | Regular 400 | 13px | 代码块、标识符 |
| Code Small | Regular 400 | 12px | 状态值、Token Display |

**备选方案：Inter**（极致简洁，零配置）

```css
font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace; /* 代码 */
```

### 2.3 间距系统

基于 8px 网格：

| Token | 值 | 场景 |
|-------|-----|------|
| `--space-xs` | 4px | 图标与文字间距 |
| `--space-sm` | 8px | 表格单元格内边距、Tag 间距 |
| `--space-md` | 12px | 卡片内边距（紧凑） |
| `--space-lg` | 16px | 卡片内边距（标准） |
| `--space-xl` | 24px | 区块间距 |
| `--space-2xl` | 32px | 页面段间距 |
| `--space-3xl` | 48px | 页面级间距 |

Ant Design 5 默认 spacing 基于 4px 网格，本项目使用 8px 缩放因子 `2`（即 `padding: 16px` 对应 token `paddingLG: 16`）。

### 2.4 阴影系统

AI-Native UI 风格推荐 minimal shadows（Flat Design 基础），仅用于层级区分：

| Token | 值 | 场景 |
|-------|-----|------|
| `--shadow-sm` | `0 1px 2px rgba(0,0,0,0.04)` | 卡片默认态（极淡） |
| `--shadow-md` | `0 4px 6px -1px rgba(0,0,0,0.05)` | 下拉菜单、弹窗 |
| `--shadow-lg` | `0 10px 15px -3px rgba(0,0,0,0.06)` | 模态框、Drawer |
| `--shadow-card` | `0 1px 2px rgba(0,0,0,0.03)` | Dashboard 统计卡片 |
| `--shadow-none` | `none` | 输入框、内嵌元素 |

### 2.5 圆角系统

| Token | 值 | 场景 |
|-------|-----|------|
| `--radius-sm` | 4px | 输入框、表格、代码块 |
| `--radius-md` | 6px | 按钮、卡片（Ant Design 默认） |
| `--radius-lg` | 8px | 模态框、Drawer |
| `--radius-xl` | 12px | 大卡片、容器 |
| `--radius-round` | 999px | 标签、徽章、头像、AI 标识 |

### 2.6 AI-Native UI 动效规范

| Token | 值 | 场景 |
|-------|-----|------|
| `--motion-instant` | 100ms | 状态切换、脉冲动画 |
| `--motion-fast` | 150ms | Hover、微交互 |
| `--motion-normal` | 200ms | 过渡、展开/收起 |
| `--motion-slow` | 300ms | 页面切换、Modal 出现 |
| `--motion-stream` | 逐字 15-30ms | SSE 流式文本渲染间隔 |

---

## 3. Ant Design 5 主题配置

Sprint 1 + 2 统一使用 Ant Design 5 的 `ConfigProvider` + AI-Native 自定义组件：

```typescript
// theme.ts — Ant Design 5 ThemeConfig + AI-Native 覆盖
import type { ThemeConfig } from 'antd';

const themeConfig: ThemeConfig = {
  token: {
    // 品牌色
    colorPrimary: '#2563EB',
    colorLink: '#2563EB',
    colorSuccess: '#10B981',
    colorWarning: '#F59E0B',
    colorError: '#DC2626',
    colorInfo: '#3B82F6',

    // 背景
    colorBgLayout: '#F8FAFC',
    colorBgContainer: '#FFFFFF',
    colorBgElevated: '#FFFFFF',
    colorBgSpotlight: '#F1F5F9',
    colorBgMask: 'rgba(15,23,42,0.45)',

    // 文字
    colorText: '#1E293B',
    colorTextSecondary: '#64748B',
    colorTextTertiary: '#94A3B8',
    colorTextQuaternary: '#CBD5E1',

    // 边框
    colorBorder: '#E2E8F0',
    colorBorderSecondary: '#F1F5F9',

    // 圆角
    borderRadius: 6,
    borderRadiusLG: 8,
    borderRadiusSM: 4,

    // 字体
    fontSize: 14,
    fontSizeHeading1: 28,
    fontSizeHeading2: 22,
    fontSizeHeading3: 18,
    fontSizeHeading4: 16,
    fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    fontFamilyCode: "'JetBrains Mono', 'Fira Code', 'Cascadia Code', 'SF Mono', monospace",

    // 间距（8px 网格基准）
    padding: 16,
    paddingXS: 8,
    paddingSM: 12,
    paddingLG: 24,
    margin: 16,
    marginXS: 8,
    marginSM: 12,
    marginLG: 24,

    // 阴影（最小化）
    boxShadow: '0 1px 2px rgba(0,0,0,0.04)',
    boxShadowSecondary: '0 4px 6px -1px rgba(0,0,0,0.05)',

    // 动效
    motionDurationFast: '0.15s',
    motionDurationMid: '0.2s',
    motionDurationSlow: '0.3s',
  },
  components: {
    Layout: {
      headerBg: '#FFFFFF',
      headerHeight: 56,
      siderBg: '#FFFFFF',
      bodyBg: '#F8FAFC',
      headerPadding: '0 24px',
    },
    Menu: {
      itemBg: 'transparent',
      itemSelectedBg: '#EFF6FF',
      itemSelectedColor: '#2563EB',
      itemHoverBg: '#F1F5F9',
      itemHeight: 44,
      iconMarginRight: 10,
      iconSize: 18,
    },
    Table: {
      headerBg: '#F8FAFC',
      headerColor: '#64748B',
      headerFontSize: 12,
      rowHoverBg: '#F1F5F9',
      borderColor: '#E2E8F0',
      paddingVertical: 10,
      paddingHorizontal: 14,
    },
    Card: {
      paddingLG: 20,
    },
    Button: {
      primaryShadow: 'none',
      fontWeight: 600,
      controlHeight: 36,
      controlHeightLG: 44,
      controlHeightSM: 28,
    },
    Modal: {
      paddingContentHorizontal: 24,
      paddingMD: 20,
    },
    Form: {
      labelColor: '#475569',
      verticalLabelPadding: '0 0 4px',
    },
    Tag: {
      lineHeight: '22px',
      fontSize: 12,
    },
    Input: {
      paddingBlock: 6,
      paddingInline: 12,
    },
    Select: {
      optionHeight: 36,
    },
    Tooltip: {
      borderRadius: 6,
    },
    Notification: {
      paddingMD: 16,
    },
  },
};

export default themeConfig;
```

### 3.1 AI-Native 样式扩展

在 `theme.ts` 外额外定义 AI-Native 专用 CSS 变量：

```css
/* ai-native-variables.css */
:root {
  /* AI 标识色 */
  --ai-accent: #6366F1;
  --ai-accent-hover: #4F46E5;
  --ai-accent-bg: #EEF2FF;
  --ai-accent-border: #C7D2FE;

  /* 消息气泡 */
  --user-bubble-bg: #2563EB;
  --user-bubble-text: #FFFFFF;
  --ai-bubble-bg: #F8FAFC;
  --ai-bubble-text: #1E293B;
  --ai-bubble-border: #E2E8F0;

  /* 聊天输入 */
  --chat-input-height: 48px;
  --chat-input-bg: #FFFFFF;

  /* 打字指示器 */
  --typing-dot-size: 8px;
  --typing-dot-color: #6366F1;
  --typing-dot-bg: #E0E7FF;

  /* 状态脉冲 */
  --pulse-online: #10B981;
  --pulse-error: #DC2626;
  --pulse-thinking: #6366F1;

  /* Agent 状态圆点 */
  --status-dot-size: 10px;
  --status-dot-online: #10B981;
  --status-dot-offline: #94A3B8;
  --status-dot-error: #DC2626;
  --status-dot-paused: #F59E0B;
}

/* Agent 状态脉冲动画 */
@keyframes pulse-online {
  0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
  50% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
}
@keyframes pulse-error {
  0%, 100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.4); }
  50% { box-shadow: 0 0 0 6px rgba(220, 38, 38, 0); }
}
@keyframes pulse-thinking {
  0%, 100% { box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.3); }
  50% { box-shadow: 0 0 0 8px rgba(99, 102, 241, 0.1); }
}

/* 打字指示器 3-dot 动画 */
@keyframes typing-dot {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}

/* 流式文本光标 */
@keyframes stream-cursor {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}
```

### 3.2 暗色模式预留

Sprint 1 不需要暗色模式，但为后续扩展预留 `algorithm: theme.darkAlgorithm` 切换路径。CSS 变量命名使用 Ant Design 5 token 系统，后续暗色模式只需切换 `ConfigProvider` 的 `algorithm` 并更新 CSS 变量。

---

## 4. 页面级设计规范

### 4.1 全局布局

```
+----------------------------------------------------------+
| Sidebar (240px)        | Header (56px)                    |
|                        | [Breadcrumb / Search / User]     |
|                        +----------------------------------+
| Logo + AI 标识          | Content Area (flex:1)            |
| [◆ Agent 图标]          |                                  |
|                        |  +-- Page Header --+             |
| • Dashboard            |  | Title    [Actions]|            |
| • Agent 管理            |  +------------------+             |
| • 知识库                |                                  |
| • 对话记录              |  Content (scroll)                 |
| • 设置                  |                                  |
|                        |                                  |
+----------------------------------------------------------+
```

| 区域 | 规格 | 说明 |
|------|------|------|
| 侧边栏宽度 | 240px | 收起态 80px，Logo 区域 48px + AI 标识标签 |
| 顶栏高度 | 56px | 白色背景，下方 1px border `#E2E8F0` |
| 内容区最小宽度 | 1024px | 响应式至 768px 时侧边栏自动收起 |
| 页面内边距 | 24px | 内容区四周 |

**AI 标识**：侧边栏底部显示 "AI Agent Platform" + `#6366F1` 紫色小圆点表示系统状态。

### 4.2 Dashboard 首页（P01）

**目的：** 提供平台整体运行状态概览，重点关注 Agent 健康度和对话指标

**页面结构：**

```
+-- 欢迎横幅（可选） ----------------------------------------+
| "欢迎回来，[用户]"   [快速创建 Agent]                       |
+-----------------------------------------------------------+

+-- KPI 行 -------------------------------------------------+
| [活跃 Agents] [今日对话] [成功率] [平均响应时间] [Pending]   |
+-----------------------------------------------------------+

+-- 双栏布局 ------------------------------------------------+
| 左栏 (flex: 1.5)          | 右栏 (flex: 1)                |
|                            |                               |
| Agent 在线/离线分布 (饼图)  | 最近对话记录 (列表)            |
| 使用 AI 紫 #6366F1 标识    | 显示 Agent 名称 + 消息片段     |
|                            |                               |
| 对话量趋势 (面积图)         | Agent 健康状态 (状态卡片)       |
| 实时流式面积图，支持暂停     | 每个 Agent：名称+状态脉冲+指标  |
|                            |                               |
| 活跃 Agent 排行 (柱状图)    | 系统运行时间 + 快速操作        |
| 显示对话数/成功率           | [创建 Agent] [查看日志] [帮助] |
+-----------------------------------------------------------+
```

**KPI 卡片设计：**

| 状态 | 设计 |
|------|------|
| 正常 | 主色 `#2563EB` 左侧 3px 色条 + 白色底色 |
| 告警 | 橙色 `#F59E0B` 色条 |
| 异常 | 红色 `#DC2626` 色条 |
| AI 指标 | AI 紫 `#6366F1` 色条（如 Thinking 耗时） |
| 卡片尺寸 | 均分 Row，每卡 `min-width: 200px` |
| 内容 | 数值（大号 28px Bold）+ 标签 + 趋势指示器（↑↓ 箭头 + 百分比） |
| 趋势 | 正增长绿色 `#10B981`，负增长红色 `#DC2626` |

**交互说明：**
- KPI 卡片支持点击跳转至对应列表页
- 图表 Hover 显示 tooltip，支持点击 drill-down
- 最近对话列表最多显示 5 条，点击跳转至对话详情
- 对话量趋势图支持暂停/恢复（响应 prefers-reduced-motion）

### 4.3 Agent 列表页（P02）

**目的：** 管理所有 Agent 实例，实时监控状态

**页面结构：**

```
+-- 操作栏 -------------------------------------------------+
| [搜索框] [状态筛选] [模型筛选] [更多筛选 ▾]  [+ 创建 Agent] |
+-----------------------------------------------------------+

+-- 统计条 -------------------------------------------------+
| 共 12 个 Agent | ● 在线 8 | ● 离线 2 | ● 错误 1 | ⏸ 暂停 1 |
| (状态圆点 + 脉冲动画)                                      |
+-----------------------------------------------------------+

+-- Agent 表格 ----------------------------------------------+
| 勾选 | Agent 名称 | 模型 | 状态 | 对话数 | 最后活跃 | 响应 | 操作 |
|------+-----------+------+------+--------+---------+------+------|
|  ☐   | 客服助手   | GPT-4| ●在线 | 1,284  | 2分钟前  | 1.2s | [⋯] |
|  ☐   | 数据提取   | Claude|●错误 | 523    | 1小时前  | —    | [⋯] |
|  ☐   | 代码审查   | GPT-4| ●离线 | 89     | 1天前   | —    | [⋯] |
+-----------------------------------------------------------+

[批量操作: 启动 | 停止 | 删除 | 导出]    [分页: < 1 2 3 ... >]
```

**状态指示器设计（AI-Native 风格）：**

```typescript
const AgentStatusConfig = {
  online:    { color: '#10B981', label: '在线', icon: '●', animation: 'pulse-online 2s infinite' },
  offline:   { color: '#94A3B8', label: '离线', icon: '●', animation: 'none' },
  error:     { color: '#DC2626', label: '错误', icon: '●', animation: 'pulse-error 1.5s infinite' },
  paused:    { color: '#F59E0B', label: '暂停', icon: '⏸', animation: 'none' },
  thinking:  { color: '#6366F1', label: '处理中', icon: '⟳', animation: 'pulse-thinking 1.5s infinite' },
};
```

**表格列扩展（v2.0 新增）：**

| 列 | 说明 |
|----|------|
| 响应 | 平均响应时间（ms），最近 10 次对话的 p50 |
| 状态脉冲 | 在线/Thinking 状态显示脉冲动画圆点 |
| 操作 | 更多操作菜单：编辑、启动对话、查看日志、克隆、删除 |
| 勾选 | 支持行多选，选中后底部批量操作栏浮现 |

**交互说明：**
- 表格行支持 Hover 高亮，点击行跳转至 Agent 详情/编辑页
- **状态脉冲指示器**：在线状态显示绿色呼吸脉冲光晕，Thinking 状态显示紫色渐变脉冲
- 批量操作：勾选后底部出现操作栏（Ant Design Table 原生支持）
- 状态筛选为多选 Tags（在线/离线/错误/暂停/处理中）
- 搜索支持实时过滤（300ms debounce）
- 空状态显示插画 + 引导创建 Agent 的 CTA
- 响应列支持排序，红色标记异常延迟（> 5s）

### 4.4 Agent 创建/编辑表单页（P03）

**目的：** 创建或编辑 Agent 配置（3 步向导 + 配置验证）

**页面结构（三步向导）：**

```
+-- 步骤条 -------------------------------------------------+
| [1. 基础设置] → [2. 模型配置] → [3. 知识库绑定]             |
+-----------------------------------------------------------+

=== 步骤 1: 基础设置 ===
[Agent 名称] ______________________________
[角色描述] — textarea，multiline
  "你是一个专业的客服助手，负责..."

[系统提示词] — textarea + 变量提示 + 语法高亮
  "请使用 {{user_name}} 称呼用户..."

[标签] [tag1] [tag2] [+]                          ← Ant Design Tag
[描述] ________________________________

[下一步 >]

=== 步骤 2: 模型配置 ===
[模型选择] [▾ GPT-4o ▼]                          ← Ant Design Select
[Temperature] [========●==========] 0.7           ← Slider（显示数值）
[Max Tokens]  [========●==========] 2048          ← Slider
[Top P]       [========●==========] 0.9           ← Slider

[高级配置] [展开 ▾]                               ← Collapse 折叠面板
  [max_iterations] [========●=] 25                ← 默认 25，范围 1-100
  [tool_delay]     [========●=] 0.5s              ← 默认 0.5s
  [context_engine] [▾ auto ▼]                     ← Select
  [temperature 覆盖] [========●]                   ← 可选覆盖

[工具集绑定]                                       ← Ant Design Checkbox.Group
  ☐ web_search    — 联网搜索
  ☐ code_executor — 代码执行
  ☐ file_reader   — 文件读取
  ☐ image_gen     — 图片生成

[< 上一步]                              [下一步 >]

=== 步骤 3: 知识库绑定 ===
[关联知识库] [▾ 选择知识库... ▼] [+ 新建知识库]    ← Ant Design Select
已选择的知识库：
  [产品文档] × [技术手册] × [FAQ 库] ×            ← Ant Design Tag (closable)

[通道绑定]
  ☐ Web UI      ☐ 飞书 Bot    ☐ 钉钉 Bot
  ☐ 企微 Bot    ☐ Slack App   ☐ Telegram Bot

[< 上一步]              [验证配置] [提交创建]
```

**关键设计决策：**

| 功能 | 实现 | 说明 |
|------|------|------|
| 配置验证 | 步骤 3 底部 "验证配置" 按钮 | 调用 `POST /api/v1/agents/{id}/validate-config`，返回 `valid/invalid + 错误详情` |
| 高级配置 | Collapse 折叠面板 | L3 Hermes Config 默认折叠，仅高级用户展开 |
| 系统提示词 | 代码编辑器风格 | 使用 `fontFamilyCode` 等宽字体，行号 |
| 步骤跳转 | 已填数据保留 | 用户可自由在步骤间导航 |

**交互说明：**
- 三步向导，每一步独立验证
- 步骤间可自由跳转（已填数据保留）
- 表单字段使用 Ant Design Form 的 rules 做实时校验
- 模型配置的 Slider 右侧显示当前值
- 工具集和知识库支持搜索过滤
- 提交流程显示 Loading + 进度提示 + 配置验证结果

### 4.5 SSE 对话界面（P04）— AI-Native 核心交互

**目的：** 与 Agent 实时对话，展现 AI-Native 流式交互体验

**页面结构：**

```
+-- 对话 Header --------------------------------------------+
| ← Agent 列表                                            |
| ◈ 客服助手  [● Thinking]  [GPT-4o]                       |
| 紫色 AI 标识 | 状态脉冲指示器 | 模型标签                   |
| [清空对话] [导出] [配置] [⋮]                              |
+-----------------------------------------------------------+

+-- 对话区域（scrollable, flex: 1）--------------------------+
|                                                            |
| —— 2026-05-20 对话开始 ——                                  |
|                                                            |
| 用户消息 ————  12:30                                     |
| ┌────────────────────────────────────────────┐           |
| │ 帮我查一下昨天的销售数据                       │           |
| └────────────────────────────────────────────┘           |
|                                                            |
| ———— AI 回复  12:31                               [👍][👎] |
| ┌────────────────────────────────────────────┐           |
| │ 好的，我来查询昨天的销售数据。                  │           |
| │                                              │           |
| │ 以下是昨天（2026-05-20）的销售概览：            │           |
| │                                              │           |
| │ | 指标 | 数值 | 环比 |          │           |
| │ |------|------|------|                       │           |
| │ | 总订单 | 1,284 | +12.3% |                  │           |
| │ | 销售额 | ¥38.2万 | +8.7% |                 │           |
| │                                              │           |
| │ [来源: 销售系统] [1]                           │           |
| └────────────────────────────────────────────┘           |
|                                                            |
| [正在输入...]                                              |
| 用户消息 ————  正在发送                                   |
| ┌────────────────────────────────────────────┐           |
| │ 展示一下数据趋势图                           │           |
| └────────────────────────────────────────────┘           |
|                                                            |
| ———— AI 回复                                              |
| ┌────────────────────────────────────────────┐           |
| │ ◆ ◆ ◆ ┃                                      │   ← 打字指示器 3-dot pulse
| │ ⟳ Agent is thinking...                     │   ← 紫色 Thinking 状态
| │                                              │           |
| │ 根据数据，销售额近7天呈上升趋势...  ┃       │   ← 流式文本 + 闪烁光标
| └────────────────────────────────────────────┘           |
|                                                            |
| ———— 置信度提示 ——————————————————————————                 |
| ⚠ 以上信息仅供参考，建议核实关键数据                        |
| [转人工]                                                    |
+-----------------------------------------------------------+

+-- 输入区域 ------------------------------------------------+
| [📎] [🧠] __________________________________ [发送 ▸]     |
| 提示词建议: [昨日销售] [创建工单] [查看日志]                |
| 状态: 已连接 ●  | 连接 ID: conn_xxx                        |
+-----------------------------------------------------------+
```

**AI-Native 交互关键设计：**

| 设计点 | 实现 | 说明 |
|--------|------|------|
| 流式文本 | 逐 Token 渲染，每 token 15-30ms 间隔 | SSE `event: token` 实时消费 |
| 打字指示器 | 3-dot pulse 动画（`#6366F1` 紫色） | AI 处理中显示 "◆ ◆ ◆" 闪烁 |
| Thinking 状态 | 紫色脉冲光晕 + "⟳ Agent is thinking..." | 参考 ChatGPT 模式，AI 紫标识 |
| 流式光标 | 闪烁竖线 `┃` 在文本末尾 | 表示流式输出正在进行 |
| 消息反馈 | 每条 AI 回复底部显示 [👍][👎] 按钮 | 用户反馈驱动改进 |
| 置信度提示条 | 根据 confidence score 显示不同颜色 | ≥0.8 绿色 / 0.6-0.8 灰色 / <0.6 黄色 + 转人工 |
| 引用来源 | `[1]` 上标嵌入，Hover 显示来源卡片 | CitationInject Stage 后注入 |
| 连接状态 | 输入区域底部显示 "已连接 ●" | 跟随 EventBus 连接追踪 |
| Tool 调用通知 | tool_start/tool_end 事件在气泡上方显示 | "🔍 正在搜索知识库..." → "✅ 找到 3 条结果" |

**关键设计决策：**

| 决策 | 选择 | 理由 |
|------|------|------|
| SSE 消费方式 | `ky.post` + `ReadableStream` + `SSESessionParser` | 对话 API 是 POST，EventSource 不支持；Parser 处理跨 chunk 截断 |
| 消息气泡方向 | 用户靠右（蓝色 `#2563EB`），AI 靠左（灰色 `#F8FAFC`） | 标准聊天 UI 模式 |
| Markdown 渲染 | `react-markdown` + `remark-gfm` + 200ms 节流 | 节流渲染避免每 Token 全文重解析的 O(n²) 问题 |
| 流式渲染 | 每 50 Token 或 200ms 批量渲染 | 平衡实时感和性能 |
| Agent 头部标识 | 紫色 AI 标识 `◈` + 状态脉冲 | AI-Native UI 风格区分 |
| 断线重连 | `last_event_id` 参数 + 自动重试 3 次 | SSE v2 协议内置支持 |
| 取消请求 | `AbortController` + `useEffect` cleanup | 组件卸载时自动取消 fetch |

**SSE 解析器与节流器配合：**

```typescript
// 前端 SSE 消费 — 带 SSESessionParser + 节流渲染 + AbortController
class SSESessionParser {
  private buffer: string = '';
  private onEvent: (eventType: string, data: any, eventId?: string) => void;
  private lastEventId: string | null = null;
  private abortController: AbortController;

  constructor(onEvent, abortController) { /* ... */ }

  feed(chunk: string): void {
    this.buffer += chunk;
    const parts = this.buffer.split('\n\n');
    this.buffer = parts.pop() || '';  // 处理跨 chunk 截断
    for (const part of parts) {
      // 解析 event:, data:, id: 字段
      // 调用 onEvent(eventType, parsedData, eventId)
    }
  }

  getLastEventId(): string | null { return this.lastEventId; }
  cancel(): void { this.abortController.abort(); }
}

// 节流渲染 — 200ms 或每 50 Token
let renderTimer: ReturnType<typeof setTimeout> | null = null;
const THROTTLE_MS = 200;
const TOKEN_BATCH_SIZE = 50;

function throttledRender() {
  tokenCount++;
  if (!renderTimer) {
    renderTimer = setTimeout(() => {
      forceRender();
      renderTimer = null;
    }, THROTTLE_MS);
  }
  if (tokenCount % TOKEN_BATCH_SIZE === 0) {
    clearTimeout(renderTimer!);
    renderTimer = null;
    forceRender();
  }
}
```

**SSE 事件类型（v2.0 与架构对齐）：**

| 事件类型 | 前端处理 | 渲染效果 |
|---------|---------|---------|
| `token` | `throttledRender()` 批量追加 | 流式文本 + 闪烁光标 |
| `tool_start` | 显示 "🔍 tool_name..." | 工具调用通知 + 紫色标识 |
| `tool_end` | 显示 "✅ tool_name: result" | 工具完成通知 |
| `source_citation` | 右上标 + Hover 卡片 | `[来源: 文档名]` 引用标记 |
| `confidence` | 更新底部置信度提示条 | 颜色 + 文字变化 |
| `done` | 停止流式光标，显示用量统计 | Token 数 + 延迟 + 成本 |
| `error` | 红色错误条 + 重试按钮 | 可恢复错误自动重连 |

**消息结构（扩展 v2.0）：**

```typescript
interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  type: 'text' | 'markdown' | 'tool_call' | 'tool_result' | 'error';
  timestamp: string; // ISO 8601 UTC
  citations?: Citation[];
  confidence?: number;          // 置信度分数（0-1）
  confidence_level?: 'high' | 'medium' | 'low';
  metadata?: {
    model?: string;
    tokens_used?: number;
    latency_ms?: number;
    tool_calls?: ToolCall[];
  };
  feedback?: 'like' | 'dislike' | null;  // 用户反馈
}
```

**交互说明：**
- 输入框支持 Enter 发送（Shift+Enter 换行）
- 消息流式渲染过程中不可编辑已发送消息
- 支持复制单条消息内容
- 支持重试（重新发送最后一条消息）
- 对话无限滚动，自动滚动至最新消息（用户主动上翻时暂停自动滚动）
- 引用来源以 `[1]` 上标形式嵌入，Hover 显示来源卡片
- 每条 AI 回复底部的 [👍][👎] 反馈按钮在 `done` 事件后激活
- 置信度提示条在 `confidence` 事件后更新

### 4.6 知识库管理页（P05）

**目的：** 管理 RAG 知识库 + 文档（Chroma + BM25 双路索引）

**页面结构：**

```
+-- 操作栏 -------------------------------------------------+
| [搜索知识库]                              [+ 新建知识库]    |
+-----------------------------------------------------------+

+-- 知识库列表（Card 网格 / 列表视图可切换）---------------------+
| ┌────────────┐ ┌────────────┐ ┌────────────┐             |
| │ 📚 产品文档  │ │ 📚 技术手册  │ │ 📚 FAQ 库   │             |
| │ 文档: 24    │ │ 文档: 56    │ │ 文档: 128   │             |
| │ 大小: 12MB  │ │ 大小: 34MB  │ │ 大小: 5MB   │             |
| │ 索引: ✓     │ │ 索引: ✓     │ │ 索引: ⟳     │ ← BM25 索引状态
| │ 更新: 2h前   │ │ 更新: 1d前   │ │ 更新: 5d前   │             |
| │ [管理] [⋯]   │ │ [管理] [⋯]   │ │ [管理] [⋯]   │             |
| └────────────┘ └────────────┘ └────────────┘             |
| ┌────────────┐                                            |
| │    +        │  ← 新建知识库占位卡（Ant Design Card）       |
| │ 新建知识库   │                                            |
| └────────────┘                                            |
+-----------------------------------------------------------+
```

**知识库索引状态标识：**

| 状态 | 图标 | 颜色 | 说明 |
|------|------|------|------|
| 同步完成 | ✓ | `#10B981` 绿色 | Chroma + BM25 双索引就绪 |
| 索引中 | ⟳ | `#6366F1` 紫色 | BM25 重建或 FTS5 同步中 |
| 未索引 | ○ | `#94A3B8` 灰色 | 仅文档上传，索引未启动 |
| 索引失败 | ✗ | `#DC2626` 红色 | BM25 重建失败，降级到 Chroma-only |

**知识库详情页面（进入后）：**

```
+-- Header -------------------------------------------------+
| ← 知识库列表   产品文档                    [⚙ 设置]         |
| [上传文档] [+ 新建文件夹] [批量操作 ▸]                      |
+-----------------------------------------------------------+

+-- 左侧文档树 (260px) | 右侧文档列表 (flex: 1)---------------+
| 产品文档/                | 名称 | 类型 | 大小 | 状态 | 日期  |
| ├── 产品手册.pdf         | --- |------|------|------|-------|
| ├── 技术规格.docx        | ...                           |
| ├── FAQ/                 |                                |
| │   ├── common.md        |                                |
| │   └── tech.md          |                                |
| └── images/              |                                |
|                          | [文档处理状态: 上传中 ⟳ → 解析中 → 索引中 → ✓ 完成]
+-----------------------------------------------------------+

+-- 检索测试面板（可折叠）------------------------------------+
| [测试查询] ___________________________ [检索]                |
| 检索模式: [● 混合检索 (Chroma + BM25)] [○ 仅向量] [○ 仅关键词] |
|                                                            |
| 结果 (Top 5):                                              |
| [1] A产品最大负载1000kg...   得分: 0.92  [来源: 产品手册.pdf] |
| [2] B产品工作温度-20~60°C... 得分: 0.85  [来源: 技术规格.docx]|
+-----------------------------------------------------------+
```

**交互说明：**
- 知识库卡片网格 + 列表视图可切换（使用 Segmented 组件）
- 文档支持拖拽上传（`multipart/form-data`），上传区域在右上
- 文档处理状态实时显示：上传中 → 解析中 → 索引中 → 已完成
- **新增检索测试面板**：实时测试 Chroma + BM25 + RRF 混合检索效果
- 检索模式支持切换：混合 / 仅向量 / 仅关键词，便于调试

### 4.7 设置页（P06）

**目的：** 平台全局配置（含模型配置、通道配置、L3 配置验证）

**页面结构（左侧导航 + 右侧内容）：**

```
+-----------------------------------------------------------+
| [设置导航]              | [内容区]                         |
|                         |                                  |
| • 通用设置               | === 通用设置 ===                  |
| • 模型配置               | 平台名称: [________________]     |
| • 工具集配置             | 语言: [▾ 简体中文 ▼]            |
| • 通道配置               |                                  |
| • 系统提示词             | === 通知设置 ===                  |
| • API 密钥              | 邮件通知: [开关]                  |
|                         | 错误告警: [开关]                  |
|                         |                                  |
|                         | [保存设置]                       |
+-----------------------------------------------------------+
```

**模型配置页：**

```
+-- 模型配置列表 --------------------------------------------+
| 名称 | Provider | 模型 | Base URL | 默认 | 操作            |
|------+----------+------+----------+------+-----------------|
| 快速模型 | OpenAI | GPT-4o | api.openai.com | ✓ | [测试] [编辑] [删除]|
| 本地模型 | Ollama | qwen2.5 | localhost:11434 | | [测试] [编辑] [删除]|
|                                                             |
| [+ 添加模型配置]                                            |
+-----------------------------------------------------------+

每个模型配置支持：
- "测试连接" 按钮 → 调用 POST /api/v1/settings/model-profiles/{id}/test
- 测试结果：✓ 绿色成功 / ✗ 红色失败 + 错误详情
```

**设计说明：**
- 使用 Ant Design 的 `Layout` + `Menu` 实现左侧导航
- 每个设置分组使用 `Card` 包裹，标题为 H4 Bold
- 模型配置页显示已注册的 LLM 模型列表（表格形式），每行支持测试连接
- API 密钥页显示密钥列表 + 生成新密钥功能
- 通道配置页显示各 IM 平台绑定状态（飞书/钉钉/企微/Slack/Telegram）

---

## 5. 核心组件设计指南

### 5.1 Agent 状态指示器（AI-Native 风格）

```typescript
// 组件：AgentStatus
// Props: { status: 'online' | 'offline' | 'error' | 'paused' | 'thinking', size?: 'sm' | 'md' | 'lg' }
// 视觉：彩色脉冲圆点 + 文字标签

const sizeMap = { sm: 8, md: 10, lg: 14 };
const statusConfig = {
  online:   { color: '#10B981', label: '在线', animation: 'pulse-online 2s infinite' },
  offline:  { color: '#94A3B8', label: '离线', animation: 'none' },
  error:    { color: '#DC2626', label: '错误', animation: 'pulse-error 1.5s infinite' },
  paused:   { color: '#F59E0B', label: '暂停', animation: 'none' },
  thinking: { color: '#6366F1', label: '处理中', animation: 'pulse-thinking 1.5s infinite' },
};
```

### 5.2 消息气泡（AI-Native 风格）

| 角色 | 对齐 | 背景色 | 文字色 | 圆角 | 阴影 |
|------|------|--------|--------|------|------|
| User | 右 | `#2563EB` | `#FFFFFF` | 12px/12px/4px/12px | none |
| Assistant | 左 | `#F8FAFC` | `#1E293B` | 4px/12px/12px/12px | none |
| System | 居中 | `transparent` | `#64748B` | — | none |

**流式消息特殊状态：**

| 状态 | 视觉效果 |
|------|---------|
| 输出中 | 文本末尾闪烁光标 `┃`，气泡底部淡蓝左边缘 |
| Thinking | 3-dot pulse "◆ ◆ ◆" + "⟳ Thinking..." 紫色标识 |
| Tool Call | 工具调用通知条：紫色背景 `#EEF2FF` + AI 紫图标 |
| 完成 | 气泡底部显示反馈按钮 [👍][👎] |

### 5.3 打字指示器组件

```tsx
// 组件：TypingIndicator
// Props: { color?: string; dotCount?: number }
// 3-dot 脉冲动画，间距 8px
const TypingIndicator = ({ color = '#6366F1', dotCount = 3 }) => (
  <div className="typing-indicator" style={{ display: 'flex', gap: 4, padding: '12px 0' }}>
    {Array.from({ length: dotCount }).map((_, i) => (
      <div key={i} className="typing-dot" style={{
        width: 8, height: 8, borderRadius: '50%',
        backgroundColor: color,
        animation: `typing-dot 1.4s ${i * 0.2s} infinite`,
      }} />
    ))}
  </div>
);
```

### 5.4 置信度提示条

```typescript
// 组件：ConfidenceBanner
// Props: { score: number; level: 'high' | 'medium' | 'low'; onTransfer?: () => void }

const confidenceConfig = {
  high:   { color: '#10B981', text: 'AI 响应可靠性较高', showTransfer: false },
  medium: { color: '#F59E0B', text: '以上信息仅供参考，建议核实关键数据', showTransfer: false },
  low:    { color: '#DC2626', text: '把握度有限，建议咨询专家', showTransfer: true },
};

// 滞后区间：高→低在 0.55 切，低→高在 0.65 切
```

### 5.5 数据表格规范

| 规格 | 值 |
|------|-----|
| 行高 | 44px（含 padding） |
| 列头背景 | `#F8FAFC` |
| 列头文字 | `#64748B` 12px SemiBold |
| 列头排序箭头 | 仅在 Hover 时显示 |
| 悬停行 | `#F1F5F9` |
| 选中行 | `#EFF6FF` |
| 每页条数 | 20（可切换 10/20/50/100） |
| 状态列 | 脉冲圆点 + 文字（左对齐） |
| 操作列 | 固定右侧，不跟随水平滚动 |

### 5.6 空状态

所有列表页统一使用 Ant Design `Empty` 组件 + AI-Native 风格插画：

```typescript
<Empty
  image={Empty.PRESENTED_IMAGE_SIMPLE}
  description="暂无 Agent，点击下方按钮创建第一个 Agent"
>
  <Button type="primary" icon={<PlusOutlined />}>
    创建 Agent
  </Button>
</Empty>
```

### 5.7 加载状态

| 类型 | 使用场景 | 组件 |
|------|---------|------|
| Skeleton | 页面初次加载 | `Card` + `Skeleton` |
| Spin | 操作中进行 | `Spin` + `tip` 属性 |
| Progress | 文档上传/处理 | `Progress` (percent) + 状态标签 |
| TypingIndicator | 对话 AI 回复中 | 自定义 3-dot 脉冲动画（紫色 `#6366F1`） |
| StreamingCursor | 流式文本输出中 | 闪烁竖线 `┃` 光标 |

### 5.8 SSE 流式对话 Hook 设计

```typescript
// hooks/useChatStream.ts
interface UseChatStreamOptions {
  agentId: string;
  conversationId?: string;
  lastEventId?: string;        // 断线重连支持
  onChunk: (chunk: string) => void;
  onToolCall: (tool: string, args: any) => void;
  onToolResult: (tool: string, result: string) => void;
  onCitation: (citation: Citation) => void;
  onConfidence: (score: number, level: string) => void;
  onComplete: (usage: TokenUsage) => void;
  onError: (error: SSEError) => void;
}

// 实现策略：
// 1. POST /api/v1/agents/{id}/chat/stream 发起对话（含 last_event_id 参数）
// 2. 使用 ky.post + ReadableStream 消费 SSE
// 3. SSESessionParser 解析 event/data/id 字段
// 4. 节流渲染（200ms / 50 Token）
// 5. AbortController 控制取消
// 6. 自动重连：onError 触发 3 次自动重试
```

---

## 6. UX 交互模式

### 6.1 批量操作

| 页面 | 批量操作 |
|------|---------|
| Agent 列表 | 启动/停止/删除/导出配置 |
| 知识库文档 | 移动/删除/下载 |
| 对话记录 | 导出/删除 |

**实现模式：** Ant Design Table 的 `rowSelection` + 底部浮动操作栏。

### 6.2 搜索与筛选

| 模式 | 实现 |
|------|------|
| 实时搜索 | 300ms debounce + `Input.Search` |
| 多选筛选 | 顶部 Tag 组，点击即筛选 |
| 高级筛选 | 筛选按钮展开 Drawer 含更多条件 |
| 筛选状态 | 激活的筛选条件在搜索栏下方以 Tag 显示，可逐个清除 |
| 状态筛选 | 使用 `AgentStatus` 组件 + 颜色指示 |

### 6.3 操作确认

| 操作 | 确认方式 |
|------|---------|
| 删除 Agent | `Modal.confirm` + 输入名称确认 |
| 批量删除 | `Modal.confirm` + 计数提示 + 5s 可撤销 |
| 停止 Agent | `Modal.confirm` |
| 离开未保存表单 | `Modal.confirm` 或 Ant Design Form 的 `warnWhenUnsavedChanges` |
| 配置验证失败 | 红框提示 + 错误详情列表 + "跳过并保存" 可选 |

### 6.4 错误处理

| 错误类型 | 用户可见反馈 |
|---------|-------------|
| API 请求失败（4xx/5xx） | `message.error` + 重试按钮 |
| SSE 连接断开 | 对话区域顶部紫色警告条 + 自动重连 3 次 + 手动重试按钮 |
| 表单验证失败 | 字段级红色提示 + 第一条错误自动聚焦 |
| 文档上传失败 | 文档卡片显示错误状态 + 重试按钮 |
| 网络离线 | 全局顶部黄色警告条 "网络已断开" |
| 配置验证失败 | 红色提示 + 错误字段列表 |

### 6.5 AI-Native 特有交互

| 交互 | 触发条件 | 视觉效果 |
|------|---------|---------|
| Thinking 状态 | SSE `tool_start` 事件 | 紫色脉冲动效 + "⟳ Agent is thinking..." |
| 流式文本 | SSE `token` 事件 | 逐字渲染 + 末尾闪烁光标 |
| 打字指示器 | AI 处理中 | 3-dot 脉冲动画（紫色） |
| Tool 调用通知 | tool_start/tool_end | 紫色通知条 + 工具名 + 结果摘要 |
| 引用卡片 | Hover `[N]` 标记 | 弹出卡片：来源文档名、段落、得分 |
| 置信度提示 | confidence 事件 | 对话底部提示条，颜色随 score 变化 |
| 连接状态 | 持续实时 | 输入区域底部 "已连接 ●" / "断开连接 ✗" |

### 6.6 Toast 通知规范

| 类型 | 持续时间 | 位置 | Ant Design API |
|------|---------|------|---------------|
| 成功 | 3s | 右上 | `message.success()` |
| 错误 | 5s | 右上 | `message.error()` |
| 警告 | 4s | 右上 | `message.warning()` |
| 信息 | 3s | 右上 | `message.info()` |
| 操作反馈 | — | 全局底部 | `notification`（重要操作） |
| AI 状态 | 持续 | 对话区域 | 自定义 `ConfidenceBanner` + `TypingIndicator` |

---

## 7. 响应式与可访问性

### 7.1 断点设计

| 断点 | 宽度 | 布局变化 |
|------|------|---------|
| XS | <576px | 侧边栏 Drawer 模式，内容单列，对话全屏 |
| SM | ≥576px | 侧边栏 Drawer 模式 |
| MD | ≥768px | 侧边栏可收起（图标模式），Dashboard 单列 |
| LG | ≥992px | 侧边栏展开，双栏 Dashboard，知识库双栏 |
| XL | ≥1200px | 完整布局，多栏 Dashboard + KPI 5 列 |

**Sprint 1 目标：** 优先保证 LG（992px）以上体验，MD 以上可用。

### 7.2 可访问性清单

| 检查项 | 标准 | 实现方式 |
|--------|------|---------|
| 色彩对比度 | WCAG AA (4.5:1) | Ant Design 5 token 自动保证 |
| 键盘导航 | 所有操作可键盘完成 | Ant Design 组件原生支持 |
| 焦点可见 | 2-3px outline | `outline` 样式 + Ant Design focus 样式 |
| 屏幕阅读器 | aria-label 完整 | 关键图标按钮添加 aria-label |
| 动效尊重 | prefers-reduced-motion | CSS `@media` + JS 检测流式渲染降级 |
| 表格排序 | aria-sort 属性 | Ant Design Table 原生支持 |
| 表单标签 | 所有输入关联 label | Ant Design Form.Item + label 属性 |
| 错误提示 | 错误信息关联输入 | Form.Item help + validateStatus |
| 图片 alt | 所有图标/图片有 alt | icon 使用 aria-label |
| **流式内容** | ARIA live region | 对话区域 `aria-live="polite"` |
| **状态变化** | 非颜色依赖 | 状态指示器使用图标 + 文字 + 颜色三重编码 |

### 7.3 动画尊重处理

```css
/* 对 prefers-reduced-motion 的全面支持 */
@media (prefers-reduced-motion: reduce) {
  .status-dot { animation: none !important; }
  .typing-dot { animation: none !important; opacity: 0.5; }
  .streaming-cursor { animation: none !important; opacity: 1; }
  .confidence-banner { transition: none !important; }
  .chart-container { animation: none !important; }

  /* 流式文本直接显示完整内容 */
  .streaming-text { animation: none !important; }
}
```

---

## 8. 实现检查清单

### Sprint 1 UI 实现优先级

| 优先级 | 页面/组件 | 依赖 | 设计参考 |
|--------|----------|------|---------|
| P0 | 全局布局（Layout/Sidebar/Header） | Ant Design Layout | AI 标识 + 侧边栏底部系统状态 |
| P0 | Agent 列表页 | Table, Tag, Select, Input.Search | 状态脉冲指示器 + 响应列 |
| P0 | Agent 创建/编辑表单 | Form, Steps, Select, Slider | 配置验证按钮 + Collapse 高级配置 |
| P0 | SSE 对话界面 | SSESessionParser + 节流渲染 | AI-Native 流式文本 + 打字指示器 |
| P1 | Dashboard 首页 | Card, Statistic, Chart.js | AI 紫 Metrics + 实时图表暂停 |
| P1 | 知识库管理页 | Card, Upload, Tree, Table | BM25 索引状态 + 检索测试面板 |
| P1 | 设置页 | Form, Menu, Switch | 模型连接测试 + 通道绑定 |
| P2 | 空状态、加载态、错误态 | Empty, Skeleton, Spin | AI-Native 风格插画 |
| P2 | 置信度提示条 | 自定义组件 | 滞后区间逻辑 + 转人工按钮 |
| P2 | 暗色模式样式预留 | algorithm 切换准备 | CSS 变量命名兼容 |

### 前 10 个 Ant Design 组件

| # | 组件 | 用途 | 自定义程度 |
|---|------|------|-----------|
| 1 | `Layout` | 全局布局框架 | 低（仅 token 配置） |
| 2 | `Table` | Agent 列表、文档列表 | 中（状态列渲染、排序） |
| 3 | `Form` | Agent 创建/编辑、设置 | 高（Step 联动 + 配置验证） |
| 4 | `Button` | 全平台操作触发 | 低（type/icon 配置） |
| 5 | `Card` | Dashboard 统计卡片、知识库卡片 | 中（色条 + hover 效果） |
| 6 | `Modal` | 确认对话框、详情弹窗 | 低 |
| 7 | `Tag` | 状态标签、筛选标签、知识库标签 | 低（color 配置） |
| 8 | `Select` | 模型选择、知识库选择 | 低 |
| 9 | `Input/Input.TextArea` | 搜索框、提示词输入 | 低（代码字体配置） |
| 10 | `Menu` | 侧边栏导航 | 中（icon + label + 底部状态） |

### AI-Native 自定义组件清单

| 组件 | 用途 | 输入 | 输出 |
|------|------|------|------|
| `AgentStatus` | 状态指示器 | `status, size` | 脉冲圆点 + 文字 |
| `TypingIndicator` | 打字指示器 | `color, dotCount` | 3-dot 脉冲 |
| `StreamingText` | 流式文本渲染 | `content, speed` | 逐字动画 + 光标 |
| `ConfidenceBanner` | 置信度提示条 | `score, level` | 彩色提示条 + 转人工 |
| `CitationPopover` | 引用来源弹窗 | `citation` | Hover 卡片 |
| `FeedbackButtons` | 赞/踩反馈 | `messageId, initial` | [👍][👎] 按钮组 |
| `ConnectionStatus` | 连接状态指示 | `status` | "已连接 ●" 指示器 |
| `ToolCallNotification` | 工具调用通知 | `tool, status, result` | 紫色通知条 |

### 前置依赖安装

```bash
# 核心
npm install antd @ant-design/icons
npm install react-router-dom zustand @tanstack/react-query ky

# 对话界面（AI-Native）
npm install react-markdown remark-gfm react-syntax-highlighter

# 图表（Dashboard）
npm install chart.js react-chartjs-2

# 校验
npm install zod

# 字体（可选）
# Plus Jakarta Sans: Google Fonts link in index.html
# JetBrains Mono: Google Fonts link in index.html

# 测试
npm install -D vitest @testing-library/react @testing-library/jest-dom
```

### Index.html 字体加载

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
```

---

> **文档生成工具：** UI/UX Pro Max v2.5 设计智能引擎（BM25 + 正则混合检索）
>
> **风格来源：** AI-Native UI (Primary) + Real-Time Monitoring + Flat Design Foundation
>
> **数据源：** 67 种 UI 样式、161 色调色板、57 种字体配对、99 条 UX 指南、161 种产品类型
>
> **架构对齐：** 架构设计 v2.0 — 3-Phase Pipeline、SSE v2 协议、AgentPool 并发隔离、背压机制
>
> **下次更新时机：** Sprint 2 工作流引擎阶段（需要 DAG 编辑器 + 多通道 Gateway 的 UI/UX 设计）
