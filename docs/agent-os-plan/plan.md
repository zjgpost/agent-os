# 项目规划文档：Agent OS 微内核编排平台

> **版本**：v1.0 | **日期**：2026-07-04 | **状态**：规划中
> **硬性约束**：本地无GPU，所有重算力任务强制使用云端API

---

## 快速导航（Claude Code读取指引）

本文档是**主入口文件**。完整规划分散在以下子文档中，请按需读取：

| 章节 | 文件路径 | 内容 | 何时读取 |
|------|---------|------|---------|
| 1. 项目背景与目标 | [01-background.md](01-background.md) | 问题陈述、KPI、反需求 | 项目启动时 |
| 2. 架构设计 | [02-architecture.md](02-architecture.md) | 架构图、数据流、ADR | 设计阶段 |
| 3. 任务分解 | [03-tasks/](03-tasks/) | 6个Phase的详细任务 | 执行阶段 |
| 3.1 Phase 1: 骨架 | [03-tasks/phase-01-skeleton.md](03-tasks/phase-01-skeleton.md) | 项目初始化、最小CLI | Week 1 |
| 3.2 Phase 2: 引擎 | [03-tasks/phase-02-engine.md](03-tasks/phase-02-engine.md) | 意图识别、LangGraph、Guard | Week 2 |
| 3.3 Phase 3: 工具 | [03-tasks/phase-03-tools.md](03-tasks/phase-03-tools.md) | MCP协议、核心工具 | Week 3 |
| 3.4 Phase 4: 插件 | [03-tasks/phase-04-plugin.md](03-tasks/phase-04-plugin.md) | 插件框架、Coding Plugin | Week 4 |
| 3.5 Phase 5: 集成 | [03-tasks/phase-05-integration.md](03-tasks/phase-05-integration.md) | 测试、性能、成本 | Week 5 |
| 3.6 Phase 6: 交付 | [03-tasks/phase-06-delivery.md](03-tasks/phase-06-delivery.md) | 文档、验收、复盘 | Week 6 |
| 4. 风险登记册 | [04-risks.md](04-risks.md) | 6大风险及应对 | 每周review |
| 5. Claude Code协作 | [05-claude-collaboration.md](05-claude-collaboration.md) | 会话模板、防漂移清单 | 每次会话 |
| 6. 验收清单 | [06-checklist.md](06-checklist.md) | 功能+非功能验收项 | 里程碑时 |
| ADR | [adr/](adr/) | 架构决策记录 | 做技术选择时 |

---

## 项目速览（一页纸）

### 一句话目标
构建一个**研发运维智能体**，接收自然语言指令，自动完成故障诊断到代码修复。

### 成功指标（KPI）
| 指标 | 目标 | 当前 |
|------|------|------|
| 意图识别准确率 | > 85% | - |
| 工具调用成功率 | > 90% | - |
| 高危操作拦截率 | 100% | - |
| 端到端完成率 | > 70% | - |
| 单次任务成本 | < $0.5 | - |

### 反需求（首期不做）
- 多租户隔离
- 模型动态路由（固定Claude 3.5）
- 插件热加载（冷加载）
- 其他领域插件
- 语音/图像输入
- 本地模型推理

### 技术栈
- 核心框架：LangGraph
- LLM API：Claude 3.5 Sonnet（云端）
- 向量库：Pgvector
- 开发工具：Claude Code

---

## 总体时间线

```
Week 1: 骨架搭建    [Phase 1] -> 项目能跑，能对话
Week 2: 核心引擎    [Phase 2] -> 意图识别 + 状态机 + 安全
Week 3: 工具生态    [Phase 3] -> MCP协议 + 核心工具
Week 4: 插件系统    [Phase 4] -> 插件框架 + Coding Plugin
Week 5: 集成测试    [Phase 5] -> 端到端测试 + 性能优化
Week 6: 打磨交付    [Phase 6] -> 文档 + 验收 + 复盘
```

---

## 当前状态

> **当前Phase**：未开始（规划阶段）
> **下一步**：开始 Phase 1 - Milestone 1.1
> **读取文件**：请读取 [03-tasks/phase-01-skeleton.md](03-tasks/phase-01-skeleton.md)

---

## 完整文档索引

### 核心文档
- [01-background.md](01-background.md) - 项目背景、目标、反需求
- [02-architecture.md](02-architecture.md) - 系统架构、数据流、ADR索引
- [04-risks.md](04-risks.md) - 风险登记册
- [05-claude-collaboration.md](05-claude-collaboration.md) - Claude Code协作规范
- [06-checklist.md](06-checklist.md) - 验收清单

### 任务文档（按Phase）
- [03-tasks/phase-01-skeleton.md](03-tasks/phase-01-skeleton.md) - Week 1: 项目初始化 + 最小CLI
- [03-tasks/phase-02-engine.md](03-tasks/phase-02-engine.md) - Week 2: 意图识别 + LangGraph + Guard
- [03-tasks/phase-03-tools.md](03-tasks/phase-03-tools.md) - Week 3: MCP协议 + 核心工具
- [03-tasks/phase-04-plugin.md](03-tasks/phase-04-plugin.md) - Week 4: 插件框架 + Coding Plugin
- [03-tasks/phase-05-integration.md](03-tasks/phase-05-integration.md) - Week 5: 集成测试 + 性能
- [03-tasks/phase-06-delivery.md](03-tasks/phase-06-delivery.md) - Week 6: 文档 + 交付

### ADR文档
- [adr/ADR-001-mcp-simplified.md](adr/ADR-001-mcp-simplified.md) - 简化版MCP协议决策
- [adr/ADR-002-model-fixed.md](adr/ADR-002-model-fixed.md) - 固定模型决策
- [adr/ADR-003-pgvector.md](adr/ADR-003-pgvector.md) - Pgvector选型决策

---

## 变更日志

| 日期 | 版本 | 变更 | 作者 |
|------|------|------|------|
| 2026-07-04 | v1.0 | 初始版本 | - |
