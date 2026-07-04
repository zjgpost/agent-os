"""工具执行器测试。"""

import pytest
from pydantic import BaseModel

from agent_os.tools.base import BaseTool, ToolCall, ToolResult
from agent_os.tools.executor import ToolExecutor
from agent_os.tools.registry import ToolRegistry


class EchoTool(BaseTool):
    name = "echo"
    description = "Echoes the input."

    async def execute(self, message: str) -> ToolResult:
        return ToolResult(success=True, output=message)


class BadTool(BaseTool):
    name = "bad"
    description = "Always fails."

    async def execute(self, **kwargs) -> ToolResult:
        raise RuntimeError("boom")


class SchemaParams(BaseModel):
    name: str
    count: int = 1


class SchemaTool(BaseTool):
    name = "schema_tool"
    description = "Needs a name."
    parameters_schema = SchemaParams

    async def execute(self, name: str, count: int = 1) -> ToolResult:
        return ToolResult(success=True, output=f"{name} x{count}")


@pytest.fixture
def registry():
    reg = ToolRegistry()
    reg.register(EchoTool())
    reg.register(BadTool())
    reg.register(SchemaTool())
    return reg


@pytest.mark.asyncio
async def test_executor_runs_tool(registry):
    executor = ToolExecutor(registry)
    result = await executor.execute(ToolCall(name="echo", arguments={"message": "hi"}))
    assert result.success is True
    assert result.output == "hi"


@pytest.mark.asyncio
async def test_executor_returns_error_for_missing_tool(registry):
    executor = ToolExecutor(registry)
    result = await executor.execute(ToolCall(name="missing", arguments={}))
    assert result.success is False
    assert "未找到" in result.error


@pytest.mark.asyncio
async def test_executor_catches_tool_exception(registry):
    executor = ToolExecutor(registry)
    result = await executor.execute(ToolCall(name="bad", arguments={}))
    assert result.success is False
    assert "执行异常" in result.error


@pytest.mark.asyncio
async def test_executor_validates_arguments(registry):
    executor = ToolExecutor(registry)
    # SchemaTool needs `name`; missing it should fail validation
    result = await executor.execute(ToolCall(name="schema_tool", arguments={"count": 2}))
    assert result.success is False
    assert "参数校验失败" in result.error


@pytest.mark.asyncio
async def test_executor_blocks_dangerous_tool_call(registry):
    executor = ToolExecutor(registry)
    result = await executor.execute(
        ToolCall(name="echo", arguments={"message": "rm -rf /"})
    )
    assert result.success is False
    assert "安全拦截" in result.error


@pytest.mark.asyncio
async def test_executor_batch(registry):
    executor = ToolExecutor(registry)
    calls = [
        ToolCall(name="echo", arguments={"message": "a"}),
        ToolCall(name="echo", arguments={"message": "b"}),
    ]
    results = await executor.execute_batch(calls)
    assert len(results) == 2
    assert results[0].output == "a"
    assert results[1].output == "b"
