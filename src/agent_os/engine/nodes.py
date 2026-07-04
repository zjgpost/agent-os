"""LangGraph 工具执行节点。

职责：
    将 AgentState 中的 tool_calls 交给 ToolExecutor 执行，
    并将结果写入 tool_results。

作者：Agent OS Team
日期：2026-07-04
"""

from typing import Any

from agent_os.engine.state import AgentState
from agent_os.tools.base import ToolCall
from agent_os.tools.executor import ToolExecutor
from agent_os.tools.registry import create_default_registry


class ToolNode:
    """图节点：执行状态中的工具调用。"""

    def __init__(self, executor: ToolExecutor | None = None) -> None:
        self.executor = executor or ToolExecutor(create_default_registry())

    async def __call__(self, state: AgentState) -> dict[str, Any]:
        """执行 tool_calls 并返回 tool_results。"""
        calls = state.get("tool_calls", [])
        if not calls:
            return {"tool_results": [], "current_node": "respond"}

        tool_calls = [ToolCall(**c) if isinstance(c, dict) else c for c in calls]
        results = await self.executor.execute_batch(tool_calls)
        return {
            "tool_results": results,
            "current_node": "respond",
        }
