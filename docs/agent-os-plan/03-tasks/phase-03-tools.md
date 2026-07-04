# Phase 3: 工具生态（Week 3）

> **目标**：实现简化版MCP协议与核心研发运维工具
> **时间**：Week 3（5个工作日）
> **前置条件**：Phase 2 完成
> **读取依赖**：请先阅读 [02-architecture.md](../02-architecture.md) 和 [adr/ADR-001-mcp-simplified.md](../adr/ADR-001-mcp-simplified.md)

---

## Milestone 3.1: 简化版MCP协议实现

**验收标准**：工具能按统一接口注册、发现、调用

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T3.1.1 | ToolResult / ToolCall 模型 | Pydantic模型定义完整 | 1h | T2.2.2 | 低 |
| T3.1.2 | BaseTool抽象基类 | 所有工具继承BaseTool | 2h | T3.1.1 | 低 |
| T3.1.3 | 工具注册中心 | 支持按名称注册与查找 | 2h | T3.1.2 | 低 |
| T3.1.4 | 工具调用执行器 | 入参校验 -> 执行 -> 结果包装 | 3h | T3.1.3 | 中 |
| T3.1.5 | 工具Schema生成 | 自动生成JSON Schema供LLM使用 | 2h | T3.1.4 | 低 |

**核心接口定义**：
```python
class ToolResult(BaseModel):
    success: bool
    output: Optional[str]
    error: Optional[str]

class BaseTool(ABC):
    name: str
    description: str
    parameters: Dict[str, Any]

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        pass
```

---

## Milestone 3.2: 核心研发运维工具

**验收标准**：3个核心工具可独立运行并通过单元测试

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T3.2.1 | 日志查询工具 (log_query) | 按时间/关键字/级别过滤日志文件 | 3h | T3.1.4 | 低 |
| T3.2.2 | 代码检索工具 (code_search) | 支持关键字与语义搜索（Pgvector） | 4h | T3.1.4 | 中 |
| T3.2.3 | 代码生成工具 (code_generate) | 根据上下文生成代码片段/补丁 | 3h | T3.1.4 | 中 |
| T3.2.4 | 工具单元测试 | 每个工具至少3个测试用例 | 2h | T3.2.3 | 低 |

**工具能力矩阵**：

| 工具名 | 输入 | 输出 | 适用场景 |
|--------|------|------|---------|
| log_query | path, keyword, level, since | 匹配的日志行 | 故障排查 |
| code_search | query, repo_path, top_k | 相关代码片段 | 代码定位 |
| code_generate | context, instruction | 代码/补丁 | 代码修复 |

---

## Milestone 3.3: 工具与状态机集成

**验收标准**：LangGraph节点能调用工具，并将结果写回状态

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T3.3.1 | ToolNode实现 | 图节点调用工具执行器 | 2h | T3.1.5, T3.2.4 | 低 |
| T3.3.2 | LLM工具选择Prompt | 让LLM决定调用哪个工具及参数 | 3h | T3.3.1 | 中 |
| T3.3.3 | 工具结果回写状态 | tool_results写入AgentState | 2h | T3.3.2 | 低 |
| T3.3.4 | 集成测试 | 端到端工具调用链路跑通 | 2h | T3.3.3 | 中 |

---

## Phase 3 完成检查清单

- [ ] T3.1.1 ToolResult / ToolCall 模型完成
- [ ] T3.1.2 BaseTool抽象基类完成
- [ ] T3.1.3 工具注册中心完成
- [ ] T3.1.4 工具调用执行器完成
- [ ] T3.1.5 工具Schema生成完成
- [ ] T3.2.1 日志查询工具完成
- [ ] T3.2.2 代码检索工具完成
- [ ] T3.2.3 代码生成工具完成
- [ ] T3.2.4 工具单元测试完成
- [ ] T3.3.1 ToolNode实现完成
- [ ] T3.3.2 LLM工具选择Prompt完成
- [ ] T3.3.3 工具结果回写状态完成
- [ ] T3.3.4 集成测试完成

**Phase 3 完成后，请读取**：[phase-04-plugin.md](phase-04-plugin.md)

---

[上一Phase: Phase 2 引擎](phase-02-engine.md) | [下一Phase: Phase 4 插件](phase-04-plugin.md) | [返回主文档](../plan.md)
