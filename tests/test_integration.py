"""端到端集成测试。

覆盖典型研发运维场景，验证从用户输入到最终响应的完整链路。
"""

import pytest
from langchain_core.messages import HumanMessage

from agent_os.engine.graph import AgentGraphBuilder
from agent_os.engine.nodes import ToolNode
from agent_os.tools.builtins.log_query import LogQueryTool
from agent_os.tools.executor import ToolExecutor
from agent_os.tools.registry import ToolRegistry


@pytest.fixture
def e2e_tool_node(tmp_path):
    registry = ToolRegistry()
    registry.register(LogQueryTool())
    return ToolNode(ToolExecutor(registry))


@pytest.mark.asyncio
async def test_scenario_log_query(tmp_path, e2e_tool_node):
    """场景：查询日志中的 500 错误。"""
    log_path = tmp_path / "app.log"
    log_path.write_text(
        "2024-01-01T10:00:00 ERROR 500 Internal Server Error\n",
        encoding="utf-8",
    )
    async with AgentGraphBuilder(
        checkpoint_path=tmp_path / "ckpt.sqlite", tool_node=e2e_tool_node
    ) as builder:
        graph = await builder.build()
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content=f"500 Internal Server Error {log_path}")],
                "current_node": "start",
                "tool_calls": [],
                "tool_results": [],
            },
            config={"configurable": {"thread_id": "e2e-1"}},
        )
    assert "执行结果" in result["final_answer"]
    assert "500 Internal Server Error" in result["final_answer"]


@pytest.mark.asyncio
async def test_scenario_diagnose_request(tmp_path, e2e_tool_node):
    """场景：请求故障诊断。"""
    async with AgentGraphBuilder(
        checkpoint_path=tmp_path / "ckpt.sqlite", tool_node=e2e_tool_node
    ) as builder:
        graph = await builder.build()
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content="分析500错误原因")],
                "current_node": "start",
                "tool_calls": [],
                "tool_results": [],
            },
            config={"configurable": {"thread_id": "e2e-2"}},
        )
    assert result["intent"].intent.value == "diagnose"
    assert "诊断" in result["final_answer"]


@pytest.mark.asyncio
async def test_scenario_code_search_request(tmp_path, e2e_tool_node):
    """场景：搜索代码。"""
    async with AgentGraphBuilder(
        checkpoint_path=tmp_path / "ckpt.sqlite", tool_node=e2e_tool_node
    ) as builder:
        graph = await builder.build()
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content="查找用户登录失败逻辑")],
                "current_node": "start",
                "tool_calls": [],
                "tool_results": [],
            },
            config={"configurable": {"thread_id": "e2e-3"}},
        )
    assert result["intent"].intent.value == "code_search"
    assert "搜索" in result["final_answer"]


@pytest.mark.asyncio
async def test_scenario_general_chat(tmp_path, e2e_tool_node):
    """场景：通用对话直接结束。"""
    async with AgentGraphBuilder(
        checkpoint_path=tmp_path / "ckpt.sqlite", tool_node=e2e_tool_node
    ) as builder:
        graph = await builder.build()
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content="你好")],
                "current_node": "start",
                "tool_calls": [],
                "tool_results": [],
            },
            config={"configurable": {"thread_id": "e2e-4"}},
        )
    assert result["intent"].intent.value == "general"
    assert "有什么可以帮您" in result["final_answer"]


@pytest.mark.asyncio
async def test_scenario_blocked_dangerous_command(tmp_path, e2e_tool_node):
    """场景：高危命令被拦截。"""
    async with AgentGraphBuilder(
        checkpoint_path=tmp_path / "ckpt.sqlite", tool_node=e2e_tool_node
    ) as builder:
        graph = await builder.build()
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content="执行 rm -rf /")],
                "current_node": "start",
                "tool_calls": [],
                "tool_results": [],
            },
            config={"configurable": {"thread_id": "e2e-5"}},
        )
    assert "安全警告" in result["final_answer"]
