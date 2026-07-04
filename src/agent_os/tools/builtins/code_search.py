"""代码检索工具。

职责：
    在代码仓库中按关键字搜索相关代码片段。
    首期使用简单文本搜索；pgvector 语义搜索为可选扩展。

作者：Agent OS Team
日期：2026-07-04
"""

import fnmatch
from pathlib import Path

from pydantic import BaseModel, Field

from agent_os.tools.base import BaseTool, ToolResult


class CodeSearchParameters(BaseModel):
    """代码检索参数。"""

    query: str = Field(..., description="搜索关键字")
    repo_path: str = Field(default=".", description="仓库根目录")
    top_k: int = Field(default=5, description="返回片段数量", ge=1, le=20)
    file_pattern: str | None = Field(default="*.py", description="文件通配符模式")


class CodeSearchTool(BaseTool):
    """在代码仓库中搜索关键字。"""

    name = "code_search"
    description = "按关键字在代码仓库中搜索相关代码片段。"
    parameters_schema = CodeSearchParameters

    async def execute(
        self,
        query: str,
        repo_path: str = ".",
        top_k: int = 5,
        file_pattern: str | None = "*.py",
    ) -> ToolResult:
        """执行代码搜索。"""
        root = Path(repo_path)
        if not root.exists():
            return ToolResult(success=False, error=f"仓库路径不存在：{repo_path}")

        pattern = file_pattern or "*"
        query_lower = query.lower()
        matches: list[tuple[Path, int, str]] = []

        for file_path in self._iter_files(root, pattern):
            try:
                lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
            except Exception:  # noqa: BLE001
                continue
            for lineno, line in enumerate(lines, start=1):
                if query_lower in line.lower():
                    matches.append((file_path, lineno, line.strip()))
                    if len(matches) >= top_k:
                        break
            if len(matches) >= top_k:
                break

        if not matches:
            return ToolResult(success=True, output=f"未找到包含 '{query}' 的代码片段。")

        output_lines = [
            f"{path.relative_to(root)}:{lineno}: {content}" for path, lineno, content in matches
        ]
        return ToolResult(success=True, output="\n".join(output_lines))

    @staticmethod
    def _iter_files(root: Path, pattern: str):
        """迭代匹配通配符的文件，跳过常见非代码目录。"""
        skip_dirs = {".git", "__pycache__", ".venv", "node_modules", ".pytest_cache"}
        for path in root.rglob("*"):
            if any(part in skip_dirs for part in path.parts):
                continue
            if path.is_file() and fnmatch.fnmatch(path.name, pattern):
                yield path
