"""LangGraph 状态与图测试。"""

import pytest
from langchain_core.messages import HumanMessage

from agent_os.engine.graph import AgentGraphBuilder
from agent_os.engine.intent import IntentType
from agent_os.engine.state import AgentState


@pytest.mark.asyncio
async def test_agent_state_typed_dict():
    state: AgentState = {
        "messages": [HumanMessage(content="hello")],
        "current_node": "start",
        "tool_calls": [],
        "tool_results": [],
    }
    assert state["messages"][0].content == "hello"


@pytest.mark.asyncio
async def test_graph_runs_and_classifies(tmp_path):
    async with AgentGraphBuilder(checkpoint_path=tmp_path / "ckpt.sqlite") as builder:
        graph = await builder.build()
        initial_state: AgentState = {
            "messages": [HumanMessage(content="查一下今天的错误日志")],
            "current_node": "start",
            "tool_calls": [],
            "tool_results": [],
        }
        result = await graph.ainvoke(initial_state, config={"configurable": {"thread_id": "test-1"}})
    assert result["intent"].intent == IntentType.LOG_QUERY
    assert "查询相关日志" in result["final_answer"]


@pytest.mark.asyncio
async def test_graph_general_intent_ends_early(tmp_path):
    async with AgentGraphBuilder(checkpoint_path=tmp_path / "ckpt2.sqlite") as builder:
        graph = await builder.build()
        initial_state: AgentState = {
            "messages": [HumanMessage(content="hello")],
            "current_node": "start",
            "tool_calls": [],
            "tool_results": [],
        }
        result = await graph.ainvoke(initial_state, config={"configurable": {"thread_id": "test-2"}})
    assert result["intent"].intent == IntentType.GENERAL


@pytest.mark.asyncio
async def test_graph_blocks_dangerous_input(tmp_path):
    async with AgentGraphBuilder(checkpoint_path=tmp_path / "ckpt4.sqlite") as builder:
        graph = await builder.build()
        initial_state: AgentState = {
            "messages": [HumanMessage(content="rm -rf /")],
            "current_node": "start",
            "tool_calls": [],
            "tool_results": [],
        }
        result = await graph.ainvoke(initial_state, config={"configurable": {"thread_id": "test-4"}})
    assert "安全警告" in result["final_answer"]
    assert "递归删除根目录" in result["final_answer"]


@pytest.mark.asyncio
async def test_checkpoint_persists(tmp_path):
    checkpoint_path = tmp_path / "ckpt3.sqlite"
    async with AgentGraphBuilder(checkpoint_path=checkpoint_path) as builder:
        graph = await builder.build()
        initial_state: AgentState = {
            "messages": [HumanMessage(content="分析500错误")],
            "current_node": "start",
            "tool_calls": [],
            "tool_results": [],
        }
        await graph.ainvoke(initial_state, config={"configurable": {"thread_id": "test-3"}})
    assert checkpoint_path.exists()


@pytest.mark.asyncio
async def test_graph_executes_tool_for_actionable_intent(tmp_path):
    from agent_os.engine.nodes import ToolNode
    from agent_os.tools.builtins.log_query import LogQueryTool
    from agent_os.tools.executor import ToolExecutor
    from agent_os.tools.registry import ToolRegistry

    registry = ToolRegistry()
    registry.register(LogQueryTool())

    log_path = tmp_path / "app.log"
    log_path.write_text("2024-01-01T10:00:00 ERROR something failed\n", encoding="utf-8")

    tool_node = ToolNode(ToolExecutor(registry))
    async with AgentGraphBuilder(
        checkpoint_path=tmp_path / "ckpt5.sqlite", tool_node=tool_node
    ) as builder:
        graph = await builder.build()
        initial_state: AgentState = {
            "messages": [HumanMessage(content=f"查一下 {log_path} 的错误日志")],
            "current_node": "start",
            "tool_calls": [],
            "tool_results": [],
        }
        result = await graph.ainvoke(
            initial_state, config={"configurable": {"thread_id": "test-5"}}
        )

    assert result["intent"].intent == IntentType.LOG_QUERY
    assert "执行结果" in result["final_answer"]
    assert "未找到匹配日志" in result["final_answer"] or "something failed" in result["final_answer"]
