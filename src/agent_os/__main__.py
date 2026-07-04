"""CLI 入口模块。

职责：
    提供 `python -m agent_os` 启动入口，初始化日志与配置，
    启动交互式命令行界面，接收用户输入并调用 LLM 返回响应。

作者：Agent OS Team
日期：2026-07-04
"""

import asyncio
import sys

from anthropic.types import MessageParam
from rich.console import Console
from rich.prompt import Prompt

from agent_os.config import get_settings
from agent_os.core.logger import configure_logging, get_logger
from agent_os.llm import LLMClient

console = Console()
logger = get_logger(__name__)

SYSTEM_PROMPT = """You are Agent OS, a helpful R&D operations assistant.
Answer concisely in the same language the user is using."""

EXIT_COMMANDS = {"/quit", "/exit", "/q", "quit", "exit"}


async def run_chat() -> None:
    """运行交互式对话循环。"""
    settings = get_settings()
    configure_logging()
    logger.info(
        "agent_os_ready",
        app_name=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
    )
    console.print(f"[bold green]{settings.app_name} ready (v{settings.app_version})[/bold green]")
    console.print("Type /quit to exit.\n")

    client = LLMClient()
    history: list[MessageParam] = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_input = Prompt.ask("[bold blue]You[/bold blue]")
        except (EOFError, KeyboardInterrupt):
            console.print("\nGoodbye!")
            break

        stripped = user_input.strip()
        if not stripped:
            continue
        if stripped.lower() in EXIT_COMMANDS:
            console.print("Goodbye!")
            break

        history.append({"role": "user", "content": stripped})
        logger.info("user_message", content=stripped)

        try:
            response = await client.chat(history, system=SYSTEM_PROMPT)
            history.append({"role": "assistant", "content": response.content})
            console.print(f"[bold magenta]Agent OS[/bold magenta]: {response.content}")
            logger.info(
                "agent_response",
                content=response.content,
                input_tokens=response.input_tokens,
                output_tokens=response.output_tokens,
                model=response.model,
            )
        except Exception as exc:
            console.print(f"[bold red]Error:[/bold red] {exc}")
            logger.error("chat_error", error=str(exc))


def main() -> None:
    """Agent OS CLI 主入口。"""
    try:
        asyncio.run(run_chat())
    except KeyboardInterrupt:
        console.print("\nGoodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
