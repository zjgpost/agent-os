"""工具基类与共享模型。

职责：
    定义简化版 MCP 协议的核心模型：ToolCall、ToolResult 与 BaseTool。
    该文件在 Phase 2 被状态机引用，在 Phase 3 扩展为完整协议实现。

作者：Agent OS Team
日期：2026-07-04
"""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    """工具调用请求。"""

    id: str = Field(default="", description="调用ID")
    name: str = Field(..., description="工具名称")
    arguments: dict[str, Any] = Field(default_factory=dict, description="调用参数")


class ToolResult(BaseModel):
    """工具执行结果。"""

    tool_call_id: str = Field(default="", description="对应调用ID")
    success: bool = Field(..., description="是否成功")
    output: str | None = Field(default=None, description="工具输出")
    error: str | None = Field(default=None, description="错误信息")


class BaseTool(ABC):
    """工具抽象基类。

    子类通过 `parameters_schema` 提供 Pydantic 模型，
    `validate_arguments` 会在执行前对入参进行校验。
    """

    name: str = ""
    description: str = ""
    parameters_schema: type[BaseModel] | None = None

    def validate_arguments(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """使用 Pydantic 校验并返回清洗后的参数。"""
        if self.parameters_schema is None:
            return arguments
        return self.parameters_schema(**arguments).model_dump()

    @abstractmethod
    async def execute(self, **kwargs: Any) -> ToolResult:
        """执行工具。"""
        ...
