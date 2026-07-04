"""工具 Schema 生成测试。"""

from pydantic import BaseModel, Field

from agent_os.tools.base import BaseTool, ToolResult
from agent_os.tools.registry import ToolRegistry
from agent_os.tools.schema import registry_to_schemas, tool_to_schema


class AddParams(BaseModel):
    a: int = Field(..., description="First number")
    b: int = Field(..., description="Second number")


class AddTool(BaseTool):
    name = "add"
    description = "Add two numbers."
    parameters_schema = AddParams

    async def execute(self, a: int, b: int) -> ToolResult:
        return ToolResult(success=True, output=str(a + b))


class NoSchemaTool(BaseTool):
    name = "no_schema"
    description = "No schema."

    async def execute(self, **kwargs) -> ToolResult:
        return ToolResult(success=True)


def test_tool_to_schema_with_parameters():
    schema = tool_to_schema(AddTool())
    assert schema["function"]["name"] == "add"
    assert "parameters" in schema["function"]
    assert schema["function"]["parameters"]["type"] == "object"


def test_tool_to_schema_without_parameters():
    schema = tool_to_schema(NoSchemaTool())
    assert schema["function"]["parameters"] == {"type": "object", "properties": {}}


def test_registry_to_schemas():
    registry = ToolRegistry()
    registry.register(AddTool())
    registry.register(NoSchemaTool())
    schemas = registry_to_schemas(registry)
    assert len(schemas) == 2
    names = {s["function"]["name"] for s in schemas}
    assert names == {"add", "no_schema"}
