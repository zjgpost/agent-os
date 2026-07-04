# Agent OS

Agent OS — 研发运维智能体微内核编排平台。

## 一句话介绍

接收自然语言指令，自动完成从故障诊断到代码修复的研发运维任务。

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
# Windows 直接调用虚拟环境解释器，无需 source 激活
.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 ANTHROPIC_API_KEY（可选，未填时进入 demo 模式）
```

### 3. 启动 CLI

```bash
.venv\Scripts\python.exe -m agent_os
```

### 4. 运行测试

```bash
.venv\Scripts\python.exe -m pytest
```

## 项目结构

```
agent-os/
├── src/agent_os/          # 核心代码
│   ├── __main__.py        # CLI 入口
│   ├── config.py          # 全局配置
│   ├── core/              # 日志与微内核工具
│   ├── engine/            # LangGraph 状态机、意图识别、安全栅栏
│   ├── llm/               # LLM 客户端与成本估算
│   ├── models/            # 消息模型
│   ├── tools/             # 工具生态（MCP 简化版）
│   └── plugins/           # 插件管理
├── tests/                 # 测试用例
├── docs/                  # 规划文档
└── pyproject.toml         # 依赖管理
```

## 架构图

```mermaid
flowchart TB
    subgraph Input["输入层"]
        User(["用户 / CLI"])
    end

    subgraph Core["Agent OS 核心"]
        CLI["__main__.py CLI"]
        Guardrails["Guardrails\n安全栅栏 / PII 脱敏"]
        Intent["Intent Classifier\n规则 + LLM Few-shot"]
        Graph["LangGraph 状态机"]
        Classify["classify"]
        Select["select_tools"]
        ToolsNode["tools"]
        Respond["respond"]
        Checkpoint[("SQLite\nCheckpoint")]
    end

    subgraph Plugins["插件与工具生态"]
        Coding["Coding 插件\n故障诊断 / 代码修复"]
        Ops["Ops 插件\n系统状态"]
        Security["Security 插件\n安全扫描"]
        Docs["Docs 插件\n文档生成"]
        Tools["内置工具\nlog_query / code_search / code_generate / system_status / security_scan / doc_generate"]
    end

    subgraph LLM["LLM 层"]
        Client["LLMClient\nClaude / Demo fallback"]
        Cost["Cost Estimator\nToken 成本估算"]
    end

    User --> CLI
    CLI --> Guardrails
    Guardrails -->|安全| Intent
    Intent -->|意图| Graph
    Graph --> Classify --> Select --> ToolsNode --> Respond
    Classify -.->|调用| Client
    Select -.->|调用| Client
    ToolsNode --> Tools
    Tools --> Coding
    Tools --> Ops
    Tools --> Security
    Tools --> Docs
    Client --> Cost
    Graph -.->|持久化| Checkpoint
```

## 核心能力

- **意图识别**：基于规则 + LLM few-shot，支持日志查询、代码搜索、故障诊断、代码修复、系统状态、安全扫描、文档生成、通用对话。
- **LangGraph 状态机**：节点化编排，支持 SQLite Checkpoint 持久化。
- **安全栅栏**：高危命令拦截、PII 脱敏、工具入参校验。
- **工具生态**：日志查询、代码搜索、代码生成、系统状态、安全扫描、文档生成，统一简化版 MCP 协议。
- **插件系统**：manifest.yaml 冷加载，内置 Coding（故障诊断 / 代码修复）、Ops（系统状态）、Security（安全扫描）、Docs（文档生成）插件。
- **成本估算**：基于 token 用量估算 LLM 调用成本。

## 当前状态

- 测试总数：87
- 状态：全部通过 ✅
- 当前阶段：Phase 1-6 已完成，已合并至 `main` 分支并部署运行。

## 开发

```bash
# 代码检查
.venv\Scripts\python.exe -m ruff check src tests

# 代码格式化
.venv\Scripts\python.exe -m ruff format src tests
```

## 许可

MIT
