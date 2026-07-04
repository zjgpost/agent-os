# Phase 4: 插件系统（Week 4）

> **目标**：实现研发运维插件，能完成端到端流程
> **时间**：Week 4（5个工作日）
> **前置条件**：Phase 3 完成
> **读取依赖**：请先阅读 [02-architecture.md](../02-architecture.md)

---

## Milestone 4.1: 插件框架

**验收标准**：插件能通过manifest加载，包含技能+提示词+配置

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T4.1.1 | manifest.yaml规范 | 定义插件配置文件格式 | 2h | T3.1.4 | 低 |
| T4.1.2 | 插件加载器 | 读取manifest，注册技能和工具 | 3h | T4.1.1 | 低 |
| T4.1.3 | 插件生命周期 | 初始化 -> 激活 -> 卸载流程 | 2h | T4.1.2 | 低 |
| T4.1.4 | 冷加载实现 | 启动时加载插件，不支持热加载（首期） | 2h | T4.1.3 | 低 |

**manifest.yaml示例**：
```yaml
plugin:
  name: coding
  version: 1.0.0
  description: 研发运维智能体插件

skills:
  - name: diagnose
    description: 故障诊断
    tools:
      - log_query
      - code_search
    prompt: prompts/diagnose.txt

  - name: code_fix
    description: 代码修复
    tools:
      - code_search
      - code_generate
    prompt: prompts/code_fix.txt

config:
  vector_store: pgvector
  default_model: claude-3-5-sonnet
```

---

## Milestone 4.2: 研发运维插件（Coding Plugin）

**验收标准**：能完成"分析500错误->定位代码->生成修复"的完整流程

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T4.2.1 | 插件结构搭建 | manifest + skills + prompts 目录结构 | 2h | T4.1.4 | 低 |
| T4.2.2 | 故障诊断技能 | 定义诊断流程图（LangGraph子图） | 4h | T4.2.1 | 高（复杂） |
| T4.2.3 | 代码修复技能 | 定义修复流程（定位->生成->验证） | 4h | T4.2.2 | 高（质量） |
| T4.2.4 | 系统提示词设计 | 为每个技能设计专用system prompt | 3h | T4.2.3 | 中（Prompt工程） |
| T4.2.5 | 向量索引构建 | 代码库向量化，存入Pgvector | 3h | T4.2.4 | 中（性能） |

---

## Phase 4 完成检查清单

- [ ] T4.1.1 manifest.yaml规范完成
- [ ] T4.1.2 插件加载器完成
- [ ] T4.1.3 插件生命周期完成
- [ ] T4.1.4 冷加载实现完成
- [ ] T4.2.1 插件结构搭建完成
- [ ] T4.2.2 故障诊断技能完成
- [ ] T4.2.3 代码修复技能完成
- [ ] T4.2.4 系统提示词设计完成
- [ ] T4.2.5 向量索引构建完成
- [ ] 端到端流程演示成功

**Phase 4 完成后，请读取**：[phase-05-integration.md](phase-05-integration.md)

---

[上一Phase: Phase 3 工具](phase-03-tools.md) | [下一Phase: Phase 5 集成](phase-05-integration.md) | [返回主文档](../plan.md)
