"""日志查询工具。

职责：
    按路径、关键字、级别、时间范围过滤日志文件内容。

作者：Agent OS Team
日期：2026-07-04
"""

import re
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field

from agent_os.tools.base import BaseTool, ToolResult


class LogQueryParameters(BaseModel):
    """日志查询参数。"""

    path: str = Field(..., description="日志文件路径")
    keyword: str | None = Field(default=None, description="关键字过滤")
    level: str | None = Field(default=None, description="日志级别过滤，如 ERROR、WARN")
    since: datetime | None = Field(default=None, description="起始时间（ISO 格式）")
    limit: int = Field(default=50, description="最大返回行数", ge=1, le=500)


class LogQueryTool(BaseTool):
    """按条件查询日志文件。"""

    name = "log_query"
    description = "按路径、关键字、级别和时间范围查询日志文件。"
    parameters_schema = LogQueryParameters

    async def execute(
        self,
        path: str,
        keyword: str | None = None,
        level: str | None = None,
        since: datetime | None = None,
        limit: int = 50,
    ) -> ToolResult:
        """执行日志查询。"""
        file_path = Path(path)
        if not file_path.exists():
            return ToolResult(success=False, error=f"日志文件不存在：{path}")

        try:
            lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=f"读取日志失败：{exc}")

        results: list[str] = []
        for line in lines:
            if keyword and keyword.lower() not in line.lower():
                continue
            if level and not self._match_level(line, level):
                continue
            if since and not self._match_since(line, since):
                continue
            results.append(line)
            if len(results) >= limit:
                break

        if not results:
            return ToolResult(success=True, output="未找到匹配日志。")

        output = "\n".join(results)
        # 避免输出过长时截断
        if len(output) > 8000:
            output = output[:8000] + "\n...（已截断）"
        return ToolResult(success=True, output=output)

    @staticmethod
    def _match_level(line: str, level: str) -> bool:
        """粗略匹配行中是否包含指定级别关键字。"""
        return bool(re.search(rf"\b{re.escape(level.upper())}\b", line, re.IGNORECASE))

    @staticmethod
    def _match_since(line: str, since: datetime) -> bool:
        """尝试从行首解析 ISO 时间，若解析失败则放行。"""
        match = re.match(r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2})", line)
        if not match:
            return True
        try:
            ts = datetime.fromisoformat(match.group(1).replace(" ", "T"))
            return ts >= since.replace(tzinfo=None)
        except ValueError:
            return True
