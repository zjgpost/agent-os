"""LangGraph 状态定义。

职责：
    定义 Agent OS 全局状态结构，支持消息历史、意图、工具调用、
    工具结果、最终答案与 Checkpoint ID 的传递。

作者：Agent OS Team
日期：2026-07-04
"""

from typing import Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from agent_os.engine.intent import Intent
from agent_os.tools.base import ToolCall, ToolResult


class AgentState(TypedDict, total=False):
    """Agent OS 全局状态。"""

    messages: Annotated[list[BaseMessage], add_messages]
    intent: Intent | None
    current_node: str
    tool_calls: list[ToolCall]
    tool_results: list[ToolResult]
    final_answer: str | None
    last_checkpoint_id: str | None
