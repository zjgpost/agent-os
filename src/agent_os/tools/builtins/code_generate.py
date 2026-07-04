"""代码生成工具。

职责：
    根据上下文与指令，调用 LLM 生成代码片段或补丁。

作者：Agent OS Team
日期：2026-07-04
"""

from pydantic import BaseModel, Field

from agent_os.llm.client import LLMClient
from agent_os.tools.base import BaseTool, ToolResult


class CodeGenerateParameters(BaseModel):
    """代码生成参数。"""

    context: str = Field(..., description="相关上下文或现有代码")
    instruction: str = Field(..., description="生成指令")
    language: str | None = Field(default="python", description="目标语言")


class CodeGenerateTool(BaseTool):
    """根据上下文生成代码片段。"""

    name = "code_generate"
    description = "根据上下文与指令生成代码片段或补丁。"
    parameters_schema = CodeGenerateParameters

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        super().__init__()
        self._llm = llm_client or LLMClient()

    async def execute(
        self,
        context: str,
        instruction: str,
        language: str = "python",
    ) -> ToolResult:
        """调用 LLM 生成代码。"""
        system = (
            "You are a senior software engineer. "
            "Generate concise, production-ready code based on the context and instruction. "
            "Output only the code block without extra explanation."

        )
        prompt = f"Language: {language}\n\nContext:\n{context}\n\nInstruction:\n{instruction}"
        messages = [{"role": "user", "content": prompt}]

        try:
            response = await self._llm.chat(messages, system=system)
            return ToolResult(success=True, output=response.content)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=f"代码生成失败：{exc}")
