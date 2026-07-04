"""工具调用执行器。

职责：
    根据 ToolCall 查找工具、校验入参、执行并包装为 ToolResult。

作者：Agent OS Team
日期：2026-07-04
"""

from agent_os.engine.guardrails import Guardrails, SafetyLevel
from agent_os.tools.base import ToolCall, ToolResult
from agent_os.tools.registry import ToolRegistry


class ToolExecutor:
    """工具执行器：连接 ToolCall 与具体工具实现。"""

    def __init__(self, registry: ToolRegistry | None = None) -> None:
        self.registry = registry or ToolRegistry()
        self.guardrails = Guardrails()

    async def execute(self, tool_call: ToolCall) -> ToolResult:
        """执行单个工具调用。"""
        safety = self.guardrails.check_tool_call(tool_call)
        if safety.level == SafetyLevel.DANGEROUS:
            return ToolResult(
                tool_call_id=tool_call.id,
                success=False,
                error=f"安全拦截：{safety.reason}",
            )

        try:
            tool = self.registry.get(tool_call.name)
        except KeyError as exc:
            return ToolResult(
                tool_call_id=tool_call.id,
                success=False,
                error=f"工具未找到：{exc}",
            )

        try:
            cleaned = tool.validate_arguments(tool_call.arguments)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(
                tool_call_id=tool_call.id,
                success=False,
                error=f"参数校验失败：{exc}",
            )

        try:
            return await tool.execute(**cleaned)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(
                tool_call_id=tool_call.id,
                success=False,
                error=f"执行异常：{exc}",
            )

    async def execute_batch(self, tool_calls: list[ToolCall]) -> list[ToolResult]:
        """顺序批量执行工具调用。"""
        results: list[ToolResult] = []
        for call in tool_calls:
            results.append(await self.execute(call))
        return results
