"""系统状态检查工具。

职责：
    检查 CPU、内存、磁盘等系统资源状态，支持运维场景。

作者：Agent OS Team
日期：2026-07-05
"""

import shutil

from pydantic import BaseModel, Field

from agent_os.tools.base import BaseTool, ToolResult


class SystemStatusParameters(BaseModel):
    """系统状态检查参数。"""

    disk_path: str = Field(default=".", description="检查磁盘使用情况的目录")


class SystemStatusTool(BaseTool):
    """获取当前系统的 CPU、内存、磁盘使用概况。"""

    name = "system_status"
    description = "检查 CPU、内存、磁盘等系统资源状态。"
    parameters_schema = SystemStatusParameters

    async def execute(self, disk_path: str = ".") -> ToolResult:
        """执行系统状态检查。"""
        try:
            import psutil
        except ImportError:  # pragma: no cover - demo fallback
            psutil = None  # type: ignore[assignment]

        lines: list[str] = []

        if psutil is not None:
            cpu = psutil.cpu_percent(interval=0.5)
            mem = psutil.virtual_memory()
            lines.append(f"CPU 使用率：{cpu}%")
            lines.append(f"内存 使用率：{mem.percent}% ({mem.used // (1024 * 1024)} MB / {mem.total // (1024 * 1024)} MB)")
        else:
            lines.append("CPU/内存：psutil 未安装，跳过。")

        try:
            usage = shutil.disk_usage(disk_path)
            total_gb = usage.total / (1024**3)
            used_gb = usage.used / (1024**3)
            free_gb = usage.free / (1024**3)
            percent = usage.used / usage.total * 100
            lines.append(
                f"磁盘 ({disk_path})：已用 {used_gb:.1f} GB / 共 {total_gb:.1f} GB，"
                f"剩余 {free_gb:.1f} GB ({percent:.1f}%)"
            )
        except Exception as exc:  # noqa: BLE001
            lines.append(f"磁盘检查失败：{exc}")

        return ToolResult(success=True, output="\n".join(lines))
