"""文档生成工具。

职责：
    根据代码上下文生成函数/类文档或更新 README 摘要。

作者：Agent OS Team
日期：2026-07-05
"""

from pydantic import BaseModel, Field

from agent_os.llm.client import LLMClient
from agent_os.tools.base import BaseTool, ToolResult


class DocGenerateParameters(BaseModel):
    """文档生成参数。"""

    context: str = Field(..., description="代码上下文或现有文档")
    doc_type: str = Field(default="docstring", description="文档类型：docstring、readme、summary")
    language: str | None = Field(default="python", description="代码语言")


class DocGenerateTool(BaseTool):
    """根据代码上下文生成文档。"""

    name = "doc_generate"
    description = "根据代码上下文生成 docstring、README 或摘要文档。"
    parameters_schema = DocGenerateParameters

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        super().__init__()
        self._llm = llm_client or LLMClient()

    async def execute(
        self,
        context: str,
        doc_type: str = "docstring",
        language: str = "python",
    ) -> ToolResult:
        """调用 LLM 生成文档。"""
        type_prompt = {
            "docstring": "Generate a concise docstring for the following code.",
            "readme": "Generate a README section based on the following context.",
            "summary": "Summarize the following code in one paragraph.",
        }.get(doc_type, "Generate documentation for the following context.")

        system = (
            "You are a technical writer. "
            "Output only the requested documentation, without extra explanation."
        )
        prompt = f"{type_prompt}\n\nLanguage: {language}\n\nContext:\n{context}"
        messages = [{"role": "user", "content": prompt}]

        try:
            response = await self._llm.chat(messages, system=system)
            return ToolResult(success=True, output=response.content)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=f"文档生成失败：{exc}")
