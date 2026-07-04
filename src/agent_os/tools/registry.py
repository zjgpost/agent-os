"""工具注册中心。

职责：
    管理所有工具的注册、发现与按名称查找，支持内置工具自动加载。

作者：Agent OS Team
日期：2026-07-04
"""

from agent_os.tools.base import BaseTool


class ToolRegistry:
    """工具注册中心。"""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """注册一个工具实例。"""
        if not tool.name:
            raise ValueError("Tool name cannot be empty")
        self._tools[tool.name] = tool

    def unregister(self, name: str) -> None:
        """注销指定名称的工具。"""
        self._tools.pop(name, None)

    def get(self, name: str) -> BaseTool:
        """按名称获取工具。"""
        if name not in self._tools:
            raise KeyError(f"Tool not found: {name}")
        return self._tools[name]

    def list_tools(self) -> list[str]:
        """返回已注册工具名称列表。"""
        return list(self._tools.keys())

    def __contains__(self, name: str) -> bool:
        return name in self._tools

    def __len__(self) -> int:
        return len(self._tools)


def create_default_registry() -> ToolRegistry:
    """创建默认注册中心并加载内置工具。"""
    from agent_os.tools.builtins.code_generate import CodeGenerateTool
    from agent_os.tools.builtins.code_search import CodeSearchTool
    from agent_os.tools.builtins.doc_generate import DocGenerateTool
    from agent_os.tools.builtins.log_query import LogQueryTool
    from agent_os.tools.builtins.security_scan import SecurityScanTool
    from agent_os.tools.builtins.system_status import SystemStatusTool

    registry = ToolRegistry()
    registry.register(LogQueryTool())
    registry.register(CodeSearchTool())
    registry.register(CodeGenerateTool())
    registry.register(SystemStatusTool())
    registry.register(SecurityScanTool())
    registry.register(DocGenerateTool())
    return registry
