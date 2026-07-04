"""工具 Schema 生成。

职责：
    将 BaseTool 的参数模型转换为 JSON Schema，供 LLM 进行工具选择。

作者：Agent OS Team
日期：2026-07-04
"""

from typing import Any

from agent_os.tools.base import BaseTool
from agent_os.tools.registry import ToolRegistry


def tool_to_schema(tool: BaseTool) -> dict[str, Any]:
    """将单个工具转换为 OpenAI 风格的 function schema。"""
    schema: dict[str, Any] = {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
        },
    }
    if tool.parameters_schema is not None:
        schema["function"]["parameters"] = tool.parameters_schema.model_json_schema()
    else:
        schema["function"]["parameters"] = {"type": "object", "properties": {}}
    return schema


def registry_to_schemas(registry: ToolRegistry) -> list[dict[str, Any]]:
    """将注册中心内所有工具转换为 schema 列表。"""
    return [tool_to_schema(registry.get(name)) for name in registry.list_tools()]
