"""工具基类测试。

覆盖：
    - ToolCall / ToolResult 模型序列化
    - BaseTool 参数 Pydantic 校验
"""

import pytest
from pydantic import BaseModel, ValidationError

from agent_os.tools.base import BaseTool, ToolCall, ToolResult


class DummySchema(BaseModel):
    """测试参数模型。"""

    command: str
    timeout: int = 30


class DummyTool(BaseTool):
    """测试工具。"""

    name = "dummy"
    description = "A dummy tool for testing."
    parameters_schema = DummySchema

    async def execute(self, **kwargs):
        return ToolResult(success=True, output="ok")


def test_tool_call_defaults():
    call = ToolCall(name="test")
    assert call.name == "test"
    assert call.arguments == {}
    assert call.id == ""


def test_tool_result_requires_success():
    with pytest.raises(ValidationError):
        ToolResult()

    result = ToolResult(success=False, error="boom")
    assert result.success is False
    assert result.error == "boom"


def test_base_tool_validates_arguments():
    tool = DummyTool()
    cleaned = tool.validate_arguments({"command": "ls", "timeout": "60"})
    assert cleaned["command"] == "ls"
    assert cleaned["timeout"] == 60


def test_base_tool_rejects_invalid_arguments():
    tool = DummyTool()
    with pytest.raises(ValidationError):
        tool.validate_arguments({"timeout": 10})


def test_base_tool_without_schema_passes_through():
    class NoSchemaTool(BaseTool):
        name = "no_schema"

        async def execute(self, **kwargs):
            return ToolResult(success=True)

    tool = NoSchemaTool()
    assert tool.validate_arguments({"anything": 1}) == {"anything": 1}
