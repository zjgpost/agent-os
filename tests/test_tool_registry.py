"""工具注册中心测试。"""

import pytest

from agent_os.tools.base import BaseTool, ToolResult
from agent_os.tools.registry import ToolRegistry, create_default_registry


class SampleTool(BaseTool):
    name = "sample"
    description = "A sample tool."

    async def execute(self, **kwargs):
        return ToolResult(success=True)


def test_register_and_get():
    registry = ToolRegistry()
    registry.register(SampleTool())
    tool = registry.get("sample")
    assert tool.name == "sample"


def test_register_empty_name_raises():
    registry = ToolRegistry()
    bad_tool = SampleTool()
    bad_tool.name = ""
    with pytest.raises(ValueError):
        registry.register(bad_tool)


def test_get_missing_tool_raises():
    registry = ToolRegistry()
    with pytest.raises(KeyError):
        registry.get("missing")


def test_list_tools():
    registry = ToolRegistry()
    registry.register(SampleTool())
    assert registry.list_tools() == ["sample"]


def test_default_registry_has_builtins():
    registry = create_default_registry()
    names = registry.list_tools()
    assert "log_query" in names
    assert "code_search" in names
    assert "code_generate" in names
