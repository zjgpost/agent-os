# Phase 1: 核心骨架（Week 1）

> **目标**：项目能跑起来，能接收输入并返回固定响应
> **时间**：Week 1（5个工作日）
> **前置条件**：无
> **读取依赖**：请先阅读 [01-background.md](../01-background.md) 和 [02-architecture.md](../02-architecture.md)

---

## Milestone 1.1: 项目初始化与环境搭建

**验收标准**：`python -m agent_os` 能启动，输出"Agent OS ready"

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T1.1.1 | 项目结构初始化 | 目录结构符合规范，README完整 | 2h | 无 | 低 |
| T1.1.2 | 依赖管理（pyproject.toml） | `pip install -e .` 成功 | 1h | T1.1.1 | 低 |
| T1.1.3 | 配置系统（Pydantic Settings） | 支持.env文件，配置项有类型校验 | 2h | T1.1.2 | 低 |
| T1.1.4 | 日志系统 | 结构化日志，支持文件和控制台输出 | 1h | T1.1.2 | 低 |

**预期目录结构**：
```
agent-os/
|-- pyproject.toml
|-- README.md
|-- .env.example
|-- src/
|   |-- agent_os/
|   |   |-- __init__.py
|   |   |-- __main__.py          # CLI入口
|   |   |-- config.py            # Pydantic配置
|   |   |-- core/
|   |   |   |-- __init__.py
|   |   |   |-- logger.py        # 日志模块
|-- tests/
|   |-- __init__.py
|-- docs/
|   |-- plan.md                  # 主文档链接
```

---

## Milestone 1.2: 最小可用CLI

**验收标准**：输入"hello"，系统能返回"Hello! I'm Agent OS"

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T1.2.1 | CLI入口实现 | `python -m agent_os` 启动交互式CLI | 2h | T1.1.4 | 低 |
| T1.2.2 | 消息模型定义 | Pydantic模型：UserMessage, AgentMessage | 1h | T1.2.1 | 低 |
| T1.2.3 | 基础LLM封装 | 封装Anthropic API调用，支持流式输出 | 3h | T1.2.2 | 中（API Key） |
| T1.2.4 | 简单对话循环 | 用户输入 -> LLM响应 -> 输出，能跑通 | 2h | T1.2.3 | 低 |

**Claude Code提示词模板**：
```
我要开始任务 T1.1.1（项目结构初始化）。
请基于以下要求生成项目骨架：
1. 使用pyproject.toml管理依赖
2. src布局结构
3. 包含基础配置和日志模块
4. 所有文件需包含头注释（职责、作者、日期）
5. 生成后运行验证命令确认无误
```

---

## Phase 1 完成检查清单

- [ ] T1.1.1 项目结构初始化完成
- [ ] T1.1.2 依赖管理配置完成
- [ ] T1.1.3 配置系统实现完成
- [ ] T1.1.4 日志系统实现完成
- [ ] T1.2.1 CLI入口实现完成
- [ ] T1.2.2 消息模型定义完成
- [ ] T1.2.3 基础LLM封装完成
- [ ] T1.2.4 简单对话循环完成
- [ ] 所有任务验收标准达标

**Phase 1 完成后，请读取**：[phase-02-engine.md](phase-02-engine.md)

---

[返回主文档](../plan.md) | [下一Phase: Phase 2 引擎](phase-02-engine.md)
