# ADR-001: 采用简化版MCP协议

## 状态
已接受 | 2026-07-04

## 背景
项目需要统一的工具调用协议，使插件能标准化地注册和使用工具。

## 选项
1. **完整MCP协议**：实现Anthropic MCP标准的全部功能
2. **简化版MCP**：参考MCP思想，定义最小可用接口
3. **自定义协议**：完全自己设计

## 决策
选择**选项2：简化版MCP**

## 理由
- MCP标准仍在快速迭代（v1.0尚未稳定）
- 完整实现需要JSON-RPC over stdio/HTTP，增加复杂度
- 从0到1阶段，进程内调用足够
- 预留Transport接口，未来可无缝迁移

## 具体设计
```python
class BaseTool(ABC):
    name: str
    description: str
    parameters: Dict[str, Any]  # JSON Schema

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        pass
```

## 后果
- **正面**：快速实现，低学习成本
- **负面**：后期需要迁移到标准MCP
- **缓解**：Transport接口预留，迁移成本低

## 相关
- [02-architecture.md](../02-architecture.md)
- [03-tasks/phase-03-tools.md](../03-tasks/phase-03-tools.md)

---

[返回主文档](../plan.md)
