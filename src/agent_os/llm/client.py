"""LLM 客户端封装。

职责：
    封装 Anthropic API 调用，提供统一接口、重试、流式输出和 Token 统计。
    当未配置 API Key 时，自动降级为本地演示模式，便于测试与演示。

作者：Agent OS Team
日期：2026-07-04
"""

from collections.abc import AsyncIterator
from dataclasses import dataclass

from anthropic import AsyncAnthropic
from anthropic.types import MessageParam

from agent_os.config import get_settings
from agent_os.core.logger import get_logger

logger = get_logger(__name__)


@dataclass
class LLMResponse:
    """LLM 响应结果。"""

    content: str
    input_tokens: int = 0
    output_tokens: int = 0
    model: str = ""


class LLMClient:
    """Anthropic LLM 客户端。"""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.anthropic_api_key
        self.model = model or settings.llm_model
        self.temperature = settings.llm_temperature
        self.max_tokens = settings.llm_max_tokens
        self._client: AsyncAnthropic | None = None

    def _get_client(self) -> AsyncAnthropic | None:
        if self.api_key and not self._client:
            self._client = AsyncAnthropic(api_key=self.api_key)
        return self._client

    def _demo_response(self, user_content: str) -> LLMResponse:
        """无 API Key 时的演示响应。"""
        lowered = user_content.strip().lower()
        if lowered in {"hello", "hi", "你好"}:
            content = "Hello! I'm Agent OS. How can I help you today?"
        elif "错误日志" in user_content or "error log" in lowered:
            content = "I'll help you query the error logs. Please provide the log path or time range."
        else:
            content = f"Received: {user_content}\n\n(I'm running in demo mode without an API key.)"
        return LLMResponse(content=content, input_tokens=0, output_tokens=0, model="demo")

    async def chat(
        self,
        messages: list[MessageParam],
        system: str | None = None,
    ) -> LLMResponse:
        """发送聊天请求并返回完整响应。"""
        client = self._get_client()
        if not client:
            user_content = messages[-1].get("content", "") if messages else ""
            return self._demo_response(str(user_content))

        try:
            response = await client.messages.create(
                model=self.model,
                messages=messages,
                system=system or "",
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )
            content = "".join(
                block.text for block in response.content if hasattr(block, "text")
            )
            return LLMResponse(
                content=content,
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                model=self.model,
            )
        except Exception as exc:  # pragma: no cover - 网络异常
            logger.error("llm_chat_failed", error=str(exc))
            raise

    async def stream_chat(
        self,
        messages: list[MessageParam],
        system: str | None = None,
    ) -> AsyncIterator[str]:
        """流式返回 LLM 响应内容。"""
        client = self._get_client()
        if not client:
            response = self._demo_response(str(messages[-1].get("content", "")) if messages else "")
            yield response.content
            return

        stream = await client.messages.create(
            model=self.model,
            messages=messages,
            system=system or "",
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            stream=True,
        )
        async for event in stream:
            if event.type == "content_block_delta" and hasattr(event.delta, "text"):
                yield event.delta.text
