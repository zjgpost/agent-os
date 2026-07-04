"""LangGraph 状态机构建器。

职责：
    基于 AgentState 构建 LangGraph 图，支持节点流转、条件边与 SQLite Checkpoint 持久化。

作者：Agent OS Team
日期：2026-07-04
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import END, START, StateGraph

from agent_os.config import get_settings
from agent_os.core.logger import get_logger
from agent_os.engine.guardrails import Guardrails, SafetyLevel
from agent_os.engine.intent import IntentClassifier, IntentType
from agent_os.engine.nodes import ToolNode
from agent_os.engine.state import AgentState
from agent_os.tools.base import ToolCall

logger = get_logger(__name__)


class AgentGraphBuilder:
    """构建 Agent OS 核心状态机图。

    推荐以异步上下文管理器方式使用，确保 SQLite 连接正确关闭：

        async with AgentGraphBuilder(path) as builder:
            graph = await builder.build()
            result = await graph.ainvoke(...)
    """

    def __init__(self, checkpoint_path: Path | None = None, tool_node: ToolNode | None = None) -> None:
        settings = get_settings()
        self.checkpoint_path = checkpoint_path or settings.checkpoint_dir / "checkpoints.sqlite"
        self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        self.classifier = IntentClassifier()
        self.guardrails = Guardrails()
        self.tool_node = tool_node or ToolNode()
        self._saver_cm: Any = None
        self._saver: AsyncSqliteSaver | None = None

    async def __aenter__(self) -> "AgentGraphBuilder":
        self._saver_cm = AsyncSqliteSaver.from_conn_string(str(self.checkpoint_path))
        self._saver = await self._saver_cm.__aenter__()
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self._saver_cm is not None:
            await self._saver_cm.__aexit__(exc_type, exc, tb)

    async def _classify_node(self, state: AgentState) -> dict[str, Any]:
        """识别意图节点，先进行安全检查。"""
        messages = state.get("messages", [])
        if not messages:
            return {"intent": None, "current_node": "end"}

        last_message = messages[-1]
        content = last_message.content if hasattr(last_message, "content") else str(last_message)

        safety = self.guardrails.check(content)
        if safety.level == SafetyLevel.DANGEROUS:
            logger.warning("safety_check_failed", reason=safety.reason)
            return {
                "intent": None,
                "current_node": "end",
                "final_answer": f"⚠️ 安全警告：{safety.reason}，该操作已被拦截。",
            }

        intent = await self.classifier.classify(content)
        logger.info("intent_classified", intent=intent.intent.value, confidence=intent.confidence)
        return {"intent": intent, "current_node": "route"}

    @staticmethod
    def _extract_path(text: str) -> str | None:
        """从文本中提取候选文件路径（简单启发式）。"""
        import re

        match = re.search(r"[A-Za-z]:[\\\w\-./\\]+\.(log|txt|py|md|json|yaml|yml)|[\w\-./\\]+\.(log|txt|py|md|json|yaml|yml)", text)
        return match.group(0) if match else None

    @staticmethod
    def _route_by_intent(state: AgentState) -> str:
        """根据意图路由到下一节点。"""
        intent = state.get("intent")
        if not intent:
            return END
        return "select_tools"

    def _select_tools_node(self, state: AgentState) -> dict[str, Any]:
        """根据意图构造工具调用列表（首期使用规则映射替代 LLM 选择）。"""
        intent = state.get("intent")
        if not intent:
            return {"tool_calls": [], "current_node": "respond"}

        last_message = state.get("messages", [])[-1]
        content = last_message.content if hasattr(last_message, "content") else str(last_message)

        tool_calls: list[ToolCall] = []
        if intent.intent == IntentType.GENERAL:
            return {"tool_calls": [], "current_node": "respond"}
        if intent.intent == IntentType.LOG_QUERY:
            path = self._extract_path(content) or "app.log"
            tool_calls.append(
                ToolCall(name="log_query", arguments={"path": path, "keyword": content[:20]})
            )
        elif intent.intent == IntentType.CODE_SEARCH:
            tool_calls.append(ToolCall(name="code_search", arguments={"query": content[:20]}))
        elif intent.intent in {IntentType.DIAGNOSE, IntentType.CODE_FIX}:
            tool_calls.append(ToolCall(name="code_search", arguments={"query": "error"}))
        elif intent.intent == IntentType.SYSTEM_STATUS:
            tool_calls.append(ToolCall(name="system_status", arguments={"disk_path": "."}))
        elif intent.intent == IntentType.SECURITY_SCAN:
            tool_calls.append(ToolCall(name="security_scan", arguments={"repo_path": ".", "scan_type": "all"}))
        elif intent.intent == IntentType.DOC_GENERATE:
            tool_calls.append(
                ToolCall(name="doc_generate", arguments={"context": content[:500], "doc_type": "summary"})
            )

        return {"tool_calls": tool_calls, "current_node": "tools"}

    async def _tools_node(self, state: AgentState) -> dict[str, Any]:
        """执行工具调用节点。"""
        return await self.tool_node(state)

    @staticmethod
    def _respond_node(state: AgentState) -> dict[str, Any]:
        """根据意图与工具结果生成响应节点。"""
        intent = state.get("intent")
        if not intent:
            return {"final_answer": "未识别到意图。"}

        answer_map = {
            IntentType.LOG_QUERY: "我将为您查询相关日志。",
            IntentType.CODE_SEARCH: "我将为您搜索相关代码。",
            IntentType.DIAGNOSE: "我将为您诊断该问题。",
            IntentType.CODE_FIX: "我将为您定位并修复代码。",
            IntentType.SYSTEM_STATUS: "我将为您检查系统资源状态。",
            IntentType.SECURITY_SCAN: "我将为您执行安全扫描。",
            IntentType.DOC_GENERATE: "我将为您生成文档。",
            IntentType.GENERAL: "请问有什么可以帮您？",
        }
        answer = answer_map.get(intent.intent, "收到，请稍候。")

        tool_results = state.get("tool_results", [])
        if tool_results:
            result_summary = "\n\n".join(
                f"工具 {i + 1} 结果：{r.output or r.error}"
                for i, r in enumerate(tool_results)
            )
            answer += f"\n\n执行结果：\n{result_summary}"

        return {"final_answer": answer, "current_node": "end"}

    async def build(self) -> StateGraph:
        """编译并返回可执行的图。"""
        if self._saver is None:
            raise RuntimeError(
                "AgentGraphBuilder must be used as an async context manager "
                "(async with AgentGraphBuilder(...) as builder)"
            )
        builder = StateGraph(AgentState)
        builder.add_node("classify", self._classify_node)
        builder.add_node("select_tools", self._select_tools_node)
        builder.add_node("tools", self._tools_node)
        builder.add_node("respond", self._respond_node)

        builder.add_edge(START, "classify")
        builder.add_conditional_edges("classify", self._route_by_intent)
        builder.add_edge("select_tools", "tools")
        builder.add_edge("tools", "respond")
        builder.add_edge("respond", END)

        return builder.compile(checkpointer=self._saver)


@asynccontextmanager
async def managed_agent_graph(checkpoint_path: Path | None = None):
    """便捷函数：以异步上下文管理器提供编译好的图。"""
    async with AgentGraphBuilder(checkpoint_path) as builder:
        yield await builder.build()


async def build_agent_graph(checkpoint_path: Path | None = None) -> StateGraph:
    """便捷函数：异步构建并编译 Agent OS 图。

    ⚠️ 此函数会打开 SQLite 连接但不负责关闭；生产环境请优先使用
    `managed_agent_graph` 上下文管理器。
    """
    builder = AgentGraphBuilder(checkpoint_path)
    await builder.__aenter__()
    return await builder.build()
