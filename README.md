# 产品需求分析工作流 (Product Analysis Workflow)

一套基于 JTBD（Jobs To Be Done）方法论的产品需求分析工作流，运行在 [Kiro](https://kiro.dev) IDE 中。

通过 8 个 AI Agent 角色协作，将一个模糊的产品方向系统性地推进为可落地的产品决策方案。

## 工作流全景

```
需求分析师 ──→ 真假需求鉴定 ──→ 数据分析师 ──→ 竞品分析专家 ──→ 竞品分析审查 ──→ 产品经理 ──→ 设计师 ──→ 设计评审
(JTBD分析)    (质量评审)      (数据验证)     (竞品调研)      (质量审查)      (产品决策)   (UI原型)   (设计审核)
     ↑              │                              ↑              │                        ↑            │
     └──── 迭代修正 ←┘                              └──── 迭代修正 ←┘                        └── 迭代修正 ←┘
```

### 8 个 Agent 角色

| 角色 | 文件 | 职责 |
|------|------|------|
| 需求分析师 | `agents/jtbd-analyst.md` | 运用 JTBD 方法论分析用户真实待办任务 |
| 真假需求鉴定 | `agents/jtbd-reviewer.md` | 评审 JTBD 分析质量，确保不是表层画像或功能罗列 |
| 数据分析师 | `agents/data-analyst.md` | 拆解数据需求，设计查询方案，解读数据结果 |
| 竞品分析专家 | `agents/competitor-analyst.md` | 紧扣需求做针对性竞品调研，支持实机体验截图 |
| 竞品分析审查 | `agents/competitor-reviewer.md` | 审查竞品报告质量（截图、分析完整性、图文对照） |
| 产品经理 | `agents/product-pm.md` | 综合各方结论做最终产品决策 |
| 设计师 | `agents/product-designer.md` | 基于产品决策输出 HTML 高保真原型 |
| 设计评审 | `agents/design-reviewer.md` | 审核设计稿是否达成产品目标 |

### 工作流程

1. **JTBD 需求分析**：需求分析师从用户生活出发，识别真实待办任务和产品机会
2. **真假需求鉴定**：鉴定师按 12 个维度评审分析质量，不合格则迭代修正
3. **数据分析**：数据分析师设计查询方案，用数据验证或推翻假设
4. **竞品分析**：竞品专家围绕待办任务调研竞品，支持 ADB 实机体验截图
5. **产品决策**：产品经理综合各方结论，输出"做什么/不做什么"的决策方案
6. **UI 设计**：设计师基于决策方案输出 HTML 原型
7. **设计评审**：评审员逐元素审核设计稿是否服务于产品目标

每个环节都有内部评审机制，评审通过后才进入下一步。最终产出物包括可视化 HTML 报告。

## 安装

### 方式一：直接复制到 Kiro 工作区

```bash
# 克隆仓库
git clone https://github.com/你的用户名/product-analysis-workflow.git

# 复制 agents 到你的 Kiro 工作区
cp -r product-analysis-workflow/agents/ 你的项目/.kiro/agents/

# 复制 steering 规则
cp product-analysis-workflow/steering/workflow-rules.md 你的项目/.kiro/steering/

# 复制工具脚本（可选，竞品分析实机体验需要）
cp -r product-analysis-workflow/tools/ 你的项目/.kiro/tools/
```

### 方式二：作为 Kiro Skill 使用

```bash
# 复制整个 skill 目录
cp -r product-analysis-workflow/ ~/.kiro/skills/product-analysis-workflow/
```

## 配置

### 必需配置

无。Agent 定义文件放到 `.kiro/agents/` 目录下即可被 Kiro 识别。

### 可选配置

#### 1. 业务知识库

在 `.kiro/knowledge/你的产品名/` 目录下放置你的业务文档（PRD、设计规范等）。产品经理和设计师 Agent 会自动读取这些文档作为决策参考。

#### 2. 数据分析接入

数据分析师 Agent 支持通过 MCP 接入你的数据仓库。在 `.kiro/settings/mcp.json` 中配置你的数据源即可。

#### 3. 竞品分析实机体验

竞品分析专家支持通过 ADB 连接安卓手机进行实机体验截图。需要：
- 安卓手机通过 USB 连接并开启 ADB 调试
- 安装 `adb` 命令行工具
- （可选）配置通义千问 API Key 用于截图内容分析：`export DASHSCOPE_API_KEY=你的key`

## 使用方式

在 Kiro 聊天中直接描述你的产品方向或问题，例如：

> "我们的 App 首页设备太多了，查找效率低，需要调研一下怎么优化"

Kiro 会自动调用对应的 Agent 开始工作流。你也可以手动指定调用某个 Agent：

> "用需求分析师分析一下这个问题"
> "让竞品分析专家看看 Apple Home 和 Google Home 怎么做的"

### 产出物

每个环节的产出物保存在 `workflow/项目名/` 目录下：

```
workflow/你的项目名/
├── 00_任务看板.md              # 整体进度
├── 01_需求分析师_JTBD分析.md    # 初版分析
├── 02_真假需求鉴定_评估.md      # 评审意见
├── 03_需求分析师_迭代版.md      # 迭代后的分析
├── 03b_真假需求鉴定_二次评估.md  # 二次评审
├── 01_需求分析_最终报告.html    # 可视化HTML报告
├── 04_数据分析师_数据方案.md     # 数据查询方案
├── 05_竞品分析_报告.md          # 竞品分析
├── 06_产品经理_产品决策.md       # 最终决策
├── 设计稿.html                  # HTML原型
└── screenshots/                 # 竞品截图
```

## 定制化

### 替换产品经理 Agent

`agents/product-pm.md` 是一个通用的产品经理模板。你可以根据自己的产品特点定制：

1. 修改知识库路径，指向你的业务文档
2. 添加你的产品特有的设计原则
3. 调整决策框架中的评估维度

### 替换设计师 Agent

`agents/product-designer.md` 是一个通用的设计师模板。你需要：

1. 替换设计规范（颜色、字号、间距、组件样式等）
2. 替换参考设计稿
3. 调整 CSS 规范速查表

### 添加新的 Agent 角色

在 `.kiro/agents/` 目录下创建新的 `.md` 文件即可。格式参考现有 Agent 定义。

## 工作流规则

`steering/workflow-rules.md` 定义了工作流的全局规则，包括：

- 交付标准（内部评审通过后才生成可视化HTML汇报）
- 沟通原则（中文交流、先想清楚再动手等）
- 任务执行原则（明确任务 vs 目标任务的区分）

你可以根据团队习惯修改这些规则。

## 方法论说明

这套工作流基于 JTBD（Jobs To Be Done）方法论，核心理念是：

- **研究"人想完成什么"，而不是"产品能做什么"**
- **先分人群，再看任务，最后才看机会**
- **区分事实、归纳、推测和待验证项**
- **每个环节都有质量评审，不合格则迭代**

真假需求鉴定的 12 个评估维度确保分析不会停留在表层画像或功能罗列。

## License

MIT
